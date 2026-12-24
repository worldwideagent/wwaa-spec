"""Refund desk of a small shop. In production for two years. Knows nothing about WWAP."""
import sqlite3
import time


class Refused(Exception):
    pass


class Desk:
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path, isolation_level=None)
        self.db.executescript("""
            create table if not exists orders(id text primary key, paid integer not null);
            create table if not exists policy(id integer primary key check (id = 1), ceiling integer, version integer not null);
            create table if not exists refunds(ref text primary key, order_id text not null, amount integer not null, at real not null);
            create table if not exists agents(name text primary key, may_refund integer not null);
            insert or ignore into policy values (1, 1500, 1);
        """)

    def add_order(self, order, paid):
        self.db.execute("insert into orders values (?, ?)", (order, paid))

    def allow(self, agent, may=True):
        self.db.execute("insert or replace into agents values (?, ?)", (agent, int(may)))

    def set_ceiling(self, pence):
        """None means that the policy service did not answer."""
        self.db.execute("update policy set ceiling = ?, version = version + 1", (pence,))

    def refund(self, ref, agent, order, amount):
        """Post one refund. The same ref returns the first posting again."""
        self.db.execute("begin immediate")
        try:
            old = self.db.execute("select order_id, amount from refunds where ref = ?", (ref,)).fetchone()
            if old:
                if old != (order, amount):
                    raise Refused("REF_REUSED")
                self.db.execute("commit")
                return {"ref": ref, "posted": True, "replayed": True}
            row = self.db.execute("select may_refund from agents where name = ?", (agent,)).fetchone()
            if not row or not row[0]:
                raise Refused("NOT_ALLOWED")
            ceiling, = self.db.execute("select ceiling from policy").fetchone()
            if ceiling is None:
                raise Refused("POLICY_UNKNOWN")
            if amount > ceiling:
                raise Refused("OVER_CEILING")
            paid, = self.db.execute("select paid from orders where id = ?", (order,)).fetchone() or (0,)
            done, = self.db.execute("select coalesce(sum(amount), 0) from refunds where order_id = ?", (order,)).fetchone()
            if amount <= 0 or done + amount > paid:
                raise Refused("NOT_COVERED")
            self.db.execute("insert into refunds values (?, ?, ?, ?)", (ref, order, amount, time.time()))
            self.db.execute("commit")
            return {"ref": ref, "posted": True, "replayed": False}
        except BaseException:
            if self.db.in_transaction:
                self.db.execute("rollback")
            raise

    def postings(self, order):
        return self.db.execute("select ref, amount from refunds where order_id = ? order by at", (order,)).fetchall()
