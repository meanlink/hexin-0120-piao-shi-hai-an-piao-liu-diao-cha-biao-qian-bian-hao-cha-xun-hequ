"""区域观察与水位。"""
from domain.inputs import fail, integer, one, rows, text


def file_sighting(conn, body, role):
    sighting = text(body, 'sighting')
    tag = text(body, 'tag')
    coast = text(body, 'coast')
    sequence = integer(body, 'sequence', 1)
    day = integer(body, 'day')
    x = integer(body, 'x', -300,300)
    y = integer(body, 'y', -300,300)
    certainty = integer(body, 'certainty', 0,100)
    surveyor = text(body, 'surveyor')
    snapshot=assert_coordinates(conn,coast,x,y)
    marker=live(conn,tag,coast)
    size=conn.execute('SELECT count(*) FROM sightings WHERE coast=? AND day=?',(coast,day)).fetchone()[0]
    if size>=snapshot['daily_limit']:
        fail('Regional manual survey capacity exhausted',code='survey_saturated')

    row_id = conn.execute(
        'INSERT INTO sightings (sighting, tag, coast, sequence, day, x, y, certainty, surveyor) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
        (sighting, tag, coast, sequence, day, x, y, certainty, surveyor,),
    ).lastrowid
    conn.execute('UPDATE sightings SET tag_serial=?,coast_revision=? WHERE sighting=?',(marker['serial'],snapshot['revision'],sighting))
    recorded = one(
        conn,
        'SELECT sighting, tag, coast, sequence, day, x, y, certainty, surveyor FROM sightings WHERE rowid=?',
        (row_id,),
    )
    return {**dict(recorded), 'row_id': row_id}



def sighting_record(conn, body, role):
    sighting = text(body, 'sighting')
    item = one(
        conn,
        'SELECT * FROM sightings WHERE sighting=?',
        (sighting,),
        'Unknown sightings reference',
    )

    return {
        **dict(item),
        'found': True,
    }



def surveyor_log(conn, body, role):
    surveyor = text(body, 'surveyor')

    data = rows(
        conn,
        'SELECT sighting,tag,sequence,day FROM sightings WHERE surveyor=? ORDER BY day,sequence,sighting  LIMIT 100',
        (surveyor,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def coastal_sequence(conn, body, role):
    coast = text(body, 'coast')

    data = rows(
        conn,
        'SELECT sequence,tag,certainty FROM sightings WHERE coast=? ORDER BY sequence  LIMIT 100',
        (coast,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def weak_sightings(conn, body, role):
    coast = text(body, 'coast')
    cutoff = integer(body, 'cutoff', 0,100)

    data = rows(
        conn,
        'SELECT sighting,x,y,certainty FROM sightings WHERE coast=? AND certainty<? ORDER BY certainty,sighting  LIMIT 100',
        (coast, cutoff,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def survey_daily(conn, body, role):
    coast = text(body, 'coast')

    data = rows(
        conn,
        'SELECT day,count(*) observed FROM sightings WHERE coast=? GROUP BY day ORDER BY day  LIMIT 100',
        (coast,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def marker_timeline(conn, body, role):
    tag = text(body, 'tag')

    data = rows(
        conn,
        'SELECT day,sequence,x,y,revision FROM sightings WHERE tag=? ORDER BY day,sequence  LIMIT 100',
        (tag,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



from domain.coast import assert_coordinates
from domain.tag import live


def coastal_frontier(conn,body,role):
    zone=text(body,'coast')
    one(conn,'SELECT coast FROM coasts WHERE coast=?',(zone,))
    water=frontier(conn,zone)
    latest=conn.execute('SELECT max(sequence) FROM sightings WHERE coast=?',(zone,)).fetchone()[0]
    return {'through':water,'latest':latest,'gap':bool(latest and latest>water)}


def frontier(conn,coast):
    cursor=0
    for row in conn.execute('SELECT sequence FROM sightings WHERE coast=? ORDER BY sequence',(coast,)):
        if row['sequence']!=cursor+1:
            break
        cursor=row['sequence']
    return cursor
