"""带区域缺口的编号查询。"""
from domain.inputs import fail, integer, one, rows, text


def certify_lookup(conn, body, role):
    lookup = text(body, 'lookup')
    coast = text(body, 'coast')
    prefix = text(body, 'prefix')
    near_x = integer(body, 'near_x', -300,300)
    near_y = integer(body, 'near_y', -300,300)
    day = integer(body, 'day')
    radius = integer(body, 'radius', 1,180)
    location=locate_drift_tag(conn,body,role)
    if len(location['hits'])!=1:
        fail('Need one current trusted marker before signing',code='uncertain_drift')
    hit=location['hits'][0]

    row_id = conn.execute(
        'INSERT INTO lookups (lookup, coast, prefix, near_x, near_y, day, radius) VALUES (?, ?, ?, ?, ?, ?, ?)',
        (lookup, coast, prefix, near_x, near_y, day, radius,),
    ).lastrowid
    conn.execute('UPDATE lookups SET resolved=?,sighting_rev=?,coast_rev=?,through_seq=? WHERE lookup=?',(hit['sighting'],hit['revision'],location['coast_rev'],location['through'],lookup))
    recorded = one(
        conn,
        'SELECT lookup, coast, prefix, near_x, near_y, day, radius FROM lookups WHERE rowid=?',
        (row_id,),
    )
    return {**dict(recorded), 'row_id': row_id}



def lookup_record(conn, body, role):
    lookup = text(body, 'lookup')
    item = one(
        conn,
        'SELECT * FROM lookups WHERE lookup=?',
        (lookup,),
        'Unknown lookups reference',
    )

    return {
        **dict(item),
        'found': True,
    }



def lookup_log(conn, body, role):
    coast = text(body, 'coast')

    data = rows(
        conn,
        'SELECT lookup,coast,resolved,through_seq,state FROM lookups WHERE coast=? ORDER BY lookup  LIMIT 100',
        (coast,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def prefix_summaries(conn, body, role):
    coast = text(body, 'coast')

    data = rows(
        conn,
        'SELECT prefix,count(*) receipts FROM lookups WHERE coast=? GROUP BY prefix ORDER BY prefix  LIMIT 100',
        (coast,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def reconfirmed_regions(conn, body, role):

    data = rows(
        conn,
        "SELECT coast,lookup,sighting_rev,through_seq FROM lookups WHERE state='located' ORDER BY coast,lookup  LIMIT 100",
        (),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def position_rechecks(conn, body, role):
    coast = text(body, 'coast')

    data = rows(
        conn,
        "SELECT lookup,resolved,sighting_rev FROM lookups WHERE coast=? AND state='needs_review' ORDER BY lookup  LIMIT 100",
        (coast,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def observation_receipts(conn, body, role):
    resolved = text(body, 'resolved')

    data = rows(
        conn,
        'SELECT lookup,prefix,coast_rev FROM lookups WHERE resolved=? ORDER BY lookup  LIMIT 100',
        (resolved,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



from domain.sighting import frontier
from domain.coast import assert_coordinates


def locate_drift_tag(conn,body,role):
    coast=text(body,'coast');prefix=text(body,'prefix').casefold()
    x=integer(body,'near_x',-300,300);y=integer(body,'near_y',-300,300);day=integer(body,'day');radius=integer(body,'radius',1,180)
    grid=assert_coordinates(conn,coast,x,y)
    seq=frontier(conn,coast)
    if conn.execute('SELECT 1 FROM sightings WHERE coast=? AND sequence>? LIMIT 1',(coast,seq)).fetchone():
        return {'hits':[],'through':seq,'reason':'sequence_gap'}
    records=rows(conn,"""
       SELECT s.sighting,s.tag,s.sequence,s.x,s.y,s.certainty,s.revision,s.day FROM sightings s JOIN tags t USING(tag)
       WHERE s.coast=? AND s.day BETWEEN ? AND ? AND s.sequence<=? AND t.state='listed'
       AND t.serial=s.tag_serial AND s.coast_revision=? AND substr(lower(s.tag),1,length(?))=?
       AND s.certainty>=40 ORDER BY s.day DESC,s.sequence DESC
    """,(coast,day-5,day,seq,grid['revision'],prefix,prefix))
    selected={}
    for item in records:
        if item['tag'] in selected:
            continue
        distance=((x-item['x'])**2+(y-item['y'])**2)**0.5
        if distance<=radius:
            selected[item['tag']]={**item,'distance':round(distance,6),
                'loss':round(distance+(100-item['certainty'])/25+0.7*(day-item['day']),6)}
    hits=sorted(selected.values(),key=lambda x:(x['loss'],x['tag']))[:20]
    return {'hits':hits,'through':seq,'coast_rev':grid['revision'],'reason':'located' if hits else 'no_trusted_trace'}


def expire(conn):
    conn.execute("""
      UPDATE lookups SET state='needs_review' WHERE state='located' AND EXISTS(
         SELECT 1 FROM sightings s JOIN coasts c USING(coast) JOIN tags t USING(tag)
          WHERE lookups.resolved=s.sighting AND (lookups.sighting_rev!=s.revision OR lookups.coast_rev!=c.revision
          OR t.state!='listed' OR c.policy!='survey'))
    """)
