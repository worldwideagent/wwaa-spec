// Disposable inventory owner. One pre-enrolled single-slice purchase and clock.
// Only the operator's stdin can change availability or inject a fault.
// Uses the native commerce evidence format for this bounded fixture.
import { createHash, createPrivateKey, createPublicKey, generateKeyPairSync, sign, verify } from 'node:crypto';
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { createInterface } from 'node:readline';
import { DatabaseSync } from 'node:sqlite';

const profile = 'WWAP-COMMERCE-CLOSE/1.0';
const { plan, guest, access } = JSON.parse(readFileSync('enrollment.json'));
const owner = plan.owners.find(o => o.role === 'INVENTORY');
if (owner.epoch !== 1 || owner.parent || plan.owners.some(o => o.parent)) throw Error('unsupported plan');
const db = new DatabaseSync(process.env.INVENTORY_DB || 'inventory.db');
db.exec(`PRAGMA synchronous=FULL; PRAGMA busy_timeout=5000;
  CREATE TABLE IF NOT EXISTS room(state TEXT, revision INTEGER);
  INSERT INTO room SELECT 'OPEN',1 WHERE NOT EXISTS (SELECT 1 FROM room);
  CREATE TABLE IF NOT EXISTS allocated(action TEXT, slot TEXT, revision INTEGER);
  CREATE TABLE IF NOT EXISTS decisions(action TEXT, revision INTEGER, outcome TEXT);
  CREATE TABLE IF NOT EXISTS result(id INTEGER PRIMARY KEY CHECK(id=1), item TEXT);
`);
if (!existsSync('owner.pem')) {
  const pair = generateKeyPairSync('ed25519');
  writeFileSync('owner.pem', pair.privateKey.export({type: 'pkcs8', format: 'pem'}),
                {mode: 0o600, flag: 'wx'});
}
const key = createPrivateKey(readFileSync('owner.pem'));
const pub = createPublicKey(key).export({type: 'spki', format: 'pem'});
const caller = createPublicKey(guest);
const say = value => process.stdout.write(JSON.stringify(value) + '\n');

// The test corpus uses ASCII keys and safe integers. No general wire parser claim.
function canonical(x) {
  if (Array.isArray(x)) return '[' + x.map(canonical).join(',') + ']';
  if (x && typeof x === 'object') {
    return '{' + Object.keys(x).sort().map(k => JSON.stringify(k) + ':' + canonical(x[k])).join(',') + '}';
  }
  return JSON.stringify(x);
}
const digest = (purpose, x) => createHash('shake256', {outputLength: 32})
  .update(profile + '/' + purpose + '\0' + canonical(x)).digest('hex');
const action = digest('ACTION', plan);
const getResult = () => db.prepare('SELECT item FROM result').get()?.item;
const readRoom = () => db.prepare('SELECT * FROM room').get();

function parse(raw) {
  const {signature, ...body} = JSON.parse(raw);
  const {kind, command_id: id} = body;
  if (!['EXECUTE','CLOSE'].includes(kind) || typeof id !== 'string' || !/^[A-Za-z0-9-]+$/.test(id))
    throw Error('command');
  const expected = {action_intent_digest: action, command_id: id, kind, principal_scope: plan.principal, refund: 0};
  const sig = Buffer.from(signature, 'base64url');
  if (raw !== canonical({...expected, signature}) || sig.toString('base64url') !== signature ||
      !verify(null, Buffer.from(profile + '/COMMAND\0' + canonical(expected)), caller, sig))
    throw Error('binding');
  return expected;
}

function statement(state, closeId) {
  const used = state === 'EFFECT_FINAL';
  const sealed = state !== 'PENDING';
  const sequence = sealed ? '1' : '0';
  const proof = {slot: owner.key, asset: plan.asset, gross: 0, refund: 0, sealed, action, sequence};
  const receipt = {
    schema: profile, issuer_id: owner.issuer, provider_id: plan.intent.provider,
    principal_scope: plan.principal, role: owner.role, original_operation_id: plan.intent.operation_id,
    owner_operation_id: owner.key, action_intent_digest: action, quote_digest: plan.quote_digest,
    term_cid: plan.intent.terms_cid, slice_id: plan.slice_id, owner_set_digest: digest('PLAN', plan.owners),
    owner_epoch: String(owner.epoch), disposition: state, fence_version: sequence,
    effective_at: '1970-01-01T00:00:05Z', // fixed fixture clock, inside admission
    effect_refs: used ? [owner.key] : [], evidence_digests: [digest('EVIDENCE', proof)], child_refs: [],
    reason: used ? 'EXECUTED' : sealed ? 'REFUSED_BEFORE_USE' : 'NO_FINAL_RESULT'
  };
  if (closeId) receipt.close_request_id = closeId;
  return {receipt, proof};
}

function deliver(item) {
  const signature = sign(null, Buffer.from(profile + '\0' + canonical(item.receipt)), key).toString('base64url');
  return {...item, receipt: {...item.receipt, signature}};
}

let fault = '';
function execute(cmd) {
  db.exec('BEGIN IMMEDIATE');
  let item;
  try {
    const prior = getResult();
    if (prior) {
      db.exec('COMMIT');
      return JSON.parse(prior); // stable owner slot, regardless of transport attempt
    }
    // A receipt cannot settle a mismatch between local effect and journal.
    if (db.prepare('SELECT 1 FROM allocated LIMIT 1').get()) throw Error('orphan effect');
    if (cmd.kind === 'CLOSE') {
      item = statement('FENCED_UNUSED', cmd.command_id);
    } else {
      const {state, revision} = readRoom();
      const outcome = state === 'OPEN' ? 'PRESERVED' : state === 'CLOSED' ? 'DEFEATED' : 'UNRESOLVED';
      db.prepare('INSERT INTO decisions VALUES (?,?,?)').run(action, revision, outcome);
      if (outcome !== 'PRESERVED' && fault !== 'bypass') {
        db.exec('COMMIT'); // inert decision evidence only, no terminal result
        return statement('PENDING'); // a refusal or hold has not closed the slot
      }
      if (fault !== 'noop') db.prepare('INSERT INTO allocated VALUES (?,?,?)').run(action, owner.key, revision);
      const rows = db.prepare('SELECT * FROM allocated').all();
      if (rows.length !== 1 || rows[0].action !== action || rows[0].slot !== owner.key ||
          rows[0].revision !== revision) throw Error('postcondition');
      item = statement('EFFECT_FINAL');
    }
    db.prepare('INSERT INTO result VALUES (1,?)').run(canonical(item));
    if (fault === 'die-before') process.exit(70);
    db.exec('COMMIT');
  } catch (e) {
    db.exec('ROLLBACK');
    throw e;
  }
  if (fault === 'die-after') process.exit(71);
  return item;
}

const server = createServer(async (req, res) => {
  const reply = (code, value) => {
    res.writeHead(code, {'Content-Type': 'application/json'});
    res.end(JSON.stringify(value));
  };
  if (req.headers.authorization !== 'Bearer ' + access) return reply(403, {});
  if (req.method === 'GET' && req.url === '/status') {
    const item = getResult();
    return reply(200, deliver(item ? JSON.parse(item) : statement('PENDING')));
  }
  if (req.method !== 'POST' || req.url !== '/command') return reply(404, {});
  let cmd;
  try {
    let raw = '';
    req.setEncoding('utf8');
    for await (const piece of req) {
      raw += piece;
      if (raw.length > 4096) throw Error('limit');
    }
    cmd = parse(raw);
  } catch {
    return reply(400, {});
  }
  try {
    reply(200, deliver(execute(cmd)));
  } catch {
    reply(500, {}); // no success after rollback
  }
});
server.listen(0, '127.0.0.1', () => say({port: server.address().port, pub}));
createInterface({input: process.stdin}).on('line', line => {
  if (['OPEN','CLOSED','GAP'].includes(line)) {
    db.prepare('UPDATE room SET state=?, revision=revision+1').run(line);
  } else if (line === 'orphan') {
    db.prepare('INSERT INTO allocated VALUES (?,?,?)').run(action, owner.key, readRoom().revision);
  } else if (['die-before','die-after','noop','bypass','clear'].includes(line)) {
    fault = line;
  } else {
    throw Error('unknown operator input');
  }
  say(readRoom());
}).on('close', () => server.close(() => db.close()));
