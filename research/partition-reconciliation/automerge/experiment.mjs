/**
 * Local document rehearsal only. This code has no wallet, signer or network.
 * Actor strings and local authorization facts are fixed synthetic test inputs.
 */
import assert from 'node:assert/strict'
import * as A from '@automerge/automerge'

const copyAs = (doc, id) => A.clone(doc, {actor: id, author: id})
const change = (doc, id, time, fn) => A.change(copyAs(doc, id), {time}, fn)
const point = doc => A.getViewPoint(doc)
const plain = doc => JSON.parse(JSON.stringify(doc))
const heads = doc => [...A.getHeads(doc)].sort()
const root = A.change(A.init({actor: '00', author: '00'}), {time: 1}, d => {
  d.sources = {r1: {status: 'ADMITTED', attribution: 'old'}}
  d.grants = {g1: {display: 'ACTIVE'}}
  d.procedures = {}
  d.uses = {}
})
const a = change(root, 'aa', 2, d => {
  d.sources.r1.status = 'WITHDRAWN'
  d.sources.r1.attribution = 'corrected'
  d.sources.r2 = {status: 'PROPOSED', replaces: 'r1'}
  d.grants.g1.display = 'REVOKED'
})
const b = change(root, 'bb', 3, d => {
  d.procedures.p1 = {requiredSource: 'r1', citedGrant: 'g1'}
})
const c = change(b, 'cc', 4, d => {
  d.uses.op1 = {procedure: 'p1', assertedPayee: 'old', allegedUnits: 100}
})
const beforeUse = point(b)
const ab = A.merge(copyAs(a, '11'), b)
const ac = A.merge(copyAs(a, '12'), c)
const ca = A.merge(copyAs(c, '13'), a)
const complete = point(ac)

function checkEqual(left, right) {
  assert.deepEqual(heads(left), heads(right))
  assert.deepEqual(plain(left), plain(right))
  assert.equal(A.equalsViewPoint(point(left), point(right)), true)
}
checkEqual(ac, ca)
assert.equal(heads(ab).length, 2)
assert.equal(heads(ac).length, 2)
const changes = [a, b, c].map(d => A.getLastLocalChange(d))
const [aa, bb, cc] = changes.map(bytes => A.decodeChange(bytes))
assert.deepEqual(aa.deps, heads(root))
assert.deepEqual(bb.deps, heads(root))
assert.deepEqual(cc.deps, heads(b))
assert.equal(A.getAllChanges(ac).length, 4)

// Traverse each map and each property in the fixture. All text edits are
// additions of whole strings. The observer does not rely on text diffs.
function conflicts(node, path = '') {
  const found = []
  for (const [key, value] of Object.entries(node)) {
    const p = path + '/' + key
    if (A.getConflicts(node, key) !== undefined) found.push(p)
    if (value && typeof value === 'object') found.push(...conflicts(value, p))
  }
  return found
}
assert.deepEqual(conflicts(ab), [])
assert.deepEqual(conflicts(ac), [])
// Positive control: the detector catches a real same-register conflict.
const disputed = change(root, 'dd', 2, d => {d.sources.r1.status = 'CONTESTED'})
const collision = A.merge(copyAs(a, '14'), disputed)
assert.deepEqual(conflicts(collision), ['/sources/r1/status'])

const problem = doc => {
  const p = doc.procedures.p1
  if (!p) return ['NO_PROCEDURE']
  const issues = []
  if (doc.sources[p.requiredSource]?.status !== 'ADMITTED') issues.push('SOURCE_REVIEW')
  if (doc.grants[p.citedGrant]?.display !== 'ACTIVE') issues.push('GRANT_RECHECK')
  return issues
}
assert.deepEqual(problem(ab), ['SOURCE_REVIEW', 'GRANT_RECHECK'])
assert.deepEqual(problem(ac), problem(ab))
assert.equal(ac.uses.op1.assertedPayee, 'old')
assert.equal(ac.sources.r1.attribution, 'corrected')

// The C change depends on B. Test all six delivery permutations, each with
// a duplicated suffix, and count deliveries that expose a missing predecessor.
const orders = ['012', '021', '102', '120', '201', '210']
let observedGap = 0
for (const order of orders) {
  let receiver = copyAs(root, '15')
  let missing = false
  for (const i of order + order) {
    ;[receiver] = A.applyChanges(receiver, [changes[Number(i)]])
    const deps = A.getMissingDeps(receiver)
    if (deps.length) {
      assert.deepEqual(deps, heads(b))
      assert.equal(receiver.uses.op1, undefined)
      missing = true
    }
  }
  if (missing) observedGap++
  assert.equal(A.getMissingDeps(receiver).length, 0)
  assert.equal(A.getAllChanges(receiver).length, 4)
  checkEqual(receiver, ac)
}
assert.equal(observedGap, 3)

const saved = A.save(ac)
const reopened = A.load(saved, {actor: '16', author: '16'})
checkEqual(reopened, ac)
// A complete ViewPoint must be supplied, including an explicit write frontier.
// This is fixture-specific shape validation, not a generic wire decoder.
function pinnedView(doc, cut) {
  if (!cut.heads?.length || !cut.writeFrontier) throw Error('INCOMPLETE_CUT')
  for (const required of [cut.heads, ...Object.values(cut.writeFrontier)]) {
    if (!A.hasHeads(doc, required)) throw Error('MISSING_HEADS')
  }
  const view = A.view(doc, cut)
  if (!A.equalsViewPoint(point(view), cut)) throw Error('VIEW_MISMATCH')
  return view
}
const atB = pinnedView(reopened, beforeUse)
checkEqual(atB, b)
assert.deepEqual(problem(atB), [])
assert.equal(A.hasHeads(root, complete.heads), false)
assert.throws(() => pinnedView(root, complete), /MISSING_HEADS/)
assert.throws(() => pinnedView(ac, {heads: heads(ac)}), /INCOMPLETE_CUT/)
assert.throws(() => pinnedView(root, {
  heads: heads(root), writeFrontier: {aa: heads(a)}
}), /MISSING_HEADS/)
// Diagnostic only. We do not rely on an exception from view() for this check.
let unguardedMissingHeadResult
try {
  unguardedMissingHeadResult = plain(A.view(root, complete))
} catch {
  unguardedMissingHeadResult = 'THREW'
}

// The same heads can name materially different displays.
const masked = A.maskAuthor(reopened, 'aa', heads(root))
const maskPoint = point(masked)
assert.deepEqual(heads(masked), heads(ac))
assert.equal(A.equalsViewPoint(maskPoint, complete), false)
assert.equal(A.isAuthorMasked(masked, 'aa'), true)
const maskedStatus = masked.sources.r1.status
assert.equal(maskedStatus, 'ADMITTED')
assert.equal(A.view(masked, complete.heads).sources.r1.status, 'ADMITTED')
assert.equal(pinnedView(masked, complete).sources.r1.status, 'WITHDRAWN')
assert.deepEqual(problem(masked), [])
assert.deepEqual(problem(A.view(masked, complete)), problem(ac))
assert.equal(A.getAllChanges(masked).length, 4) // display filter, no erasure
checkEqual(A.revealAuthor(masked, 'aa'), ac)

// Separate, synthetic owner context. This function never produces a transfer.
// It must use an independently pinned snapshot and the latest external owner
// decisions. No Boolean below is read from the replicated document.
const historicalReceipt = Object.freeze({id: 'op1', paidUnits: 60, payee: 'old'})
function review(doc, local) {
  if (!A.hasHeads(doc, complete.heads) || !A.equalsViewPoint(point(doc), complete)) return 'UNAPPROVED_CUT'
  if (local.validatedRevision !== 'p1-repaired') return 'KNOWLEDGE_REVIEW'
  if (local.freshGrant !== 'g2') return 'AUTHORITY_REVIEW'
  if (local.caseId !== 'case-op1' || local.recognizedAward !== 40) return 'SCOPE_REVIEW'
  if (local.reservedUnits !== 40 || local.remainingDue !== 40) return 'FUNDING_REVIEW'
  return 'RECHECK_AT_OWNER_COMMIT'
}
const external = {validatedRevision: 'p1-repaired', freshGrant: 'g2',
  caseId: 'case-op1', recognizedAward: 40, reservedUnits: 40, remainingDue: 40}
assert.equal(review(atB, external), 'UNAPPROVED_CUT')
assert.equal(review(ac, {}), 'KNOWLEDGE_REVIEW')
assert.equal(review(ac, {...external, freshGrant: 'g1'}), 'AUTHORITY_REVIEW')
assert.equal(review(ac, {...external, caseId: 'case-op2'}), 'SCOPE_REVIEW')
assert.equal(review(ac, {...external, reservedUnits: 39}), 'FUNDING_REVIEW')
assert.equal(review(ac, {...external, remainingDue: 0}), 'FUNDING_REVIEW')
assert.equal(review(ac, external), 'RECHECK_AT_OWNER_COMMIT')
assert.deepEqual(historicalReceipt, {id: 'op1', paidUnits: 60, payee: 'old'})

console.log(JSON.stringify({
  upstream: 'Automerge 3.6.0', transport: 'local binary changes', historyChanges: 4,
  ordersTested: orders.length, deliveriesPerOrder: 6, ordersWithDependencyGap: observedGap,
  nativeConflictPaths: conflicts(ac), positiveControlPaths: conflicts(collision),
  staleReferences: problem(ac), payeeMismatch: ac.uses.op1.assertedPayee !== ac.sources.r1.attribution,
  beforeUse, complete, maskPoint,
  fullStatus: ac.sources.r1.status, maskedStatus,
  unguardedMissingHeadResult, guardedMissingHeadResult: 'MISSING_HEADS',
  sameHeadsDifferentView: !A.equalsViewPoint(maskPoint, complete),
  originalReceipt: historicalReceipt,
  withoutOwnerEvidence: review(ac, {}), withOwnerEvidence: review(ac, external),
  postings: 0
}, null, 2))
