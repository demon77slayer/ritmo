"""Pure simulation of a receipt lifecycle. NOT a receipt verifier, no endpoints or real billing.
Only deterministic fixtures authored by a test runner are allowed. Never import in production.
"""
PLANS={'monthly':299,'annual':1999,'lifetime':5999}

def entitlement(events, now):
    """Evaluate hypothetical trusted fixture events in ascending revision order.
    Purchase state is per transaction, and refunds cannot grant access.
    """
    if type(now) is not int or now<0:raise ValueError('invalid synthetic clock')
    receipts={}; ids={}
    for e in events:
        if e.get('environment')!='local-fixture' or e.get('synthetic') is not True:raise ValueError('no real receipt accepted')
        event=e.get('event'); tx=e.get('tx'); plan=e.get('plan'); status=e.get('status'); rev=e.get('revision'); expires=e.get('expires')
        if not isinstance(event,str) or not event.startswith('demo-') or not isinstance(tx,str) or not tx.startswith('demo-') or plan not in PLANS or status not in ('pending','active','expired','refunded','revoked') or type(rev) is not int or rev<1:raise ValueError('invalid fixture')
        if plan=='lifetime':
            if expires is not None:raise ValueError('lifetime expiration not applicable')
        elif type(expires) is not int or expires<0:raise ValueError('invalid expiry')
        normalized=(tx,plan,status,rev,expires)
        if event in ids:
            if ids[event]!=normalized:raise ValueError('duplicate event differs')
            continue
        ids[event]=normalized
        prev=receipts.get(tx)
        if prev:
            if prev[1]!=plan:raise ValueError('different plan for same synthetic transaction')
            if rev<prev[3]:continue
            if rev==prev[3]:
                if prev!=normalized:raise ValueError('conflicting revision')
                continue
            if prev[2] in ('refunded','revoked') and status=='active':raise ValueError('revoked transaction cannot be resurrected')
        receipts[tx]=normalized
    available=[r for r in receipts.values() if r[2]=='active' and (r[1]=='lifetime' or r[4]>now)]
    return {'plus':bool(available),'plans':sorted(set(r[1] for r in available)),'environment':'local-fixture'}
