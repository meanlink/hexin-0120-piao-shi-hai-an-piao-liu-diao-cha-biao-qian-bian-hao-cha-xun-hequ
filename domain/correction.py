"""观察位置更正链。"""
from domain.inputs import fail, integer, one, rows, text


def adjust_sighting(conn, body, role):
    correction = text(body, 'correction')
    sighting = text(body, 'sighting')
    old_revision = integer(body, 'old_revision', 1)
    x = integer(body, 'x', -300,300)
    y = integer(body, 'y', -300,300)
    reason = text(body, 'reason')
    observation=one(conn,'SELECT * FROM sightings WHERE sighting=?',(sighting,))
    assert_coordinates(conn,observation['coast'],x,y)
    if observation['revision']!=old_revision:
        fail('The survey region already revised this sighting',code='revision_conflict')
    if (observation['x'],observation['y'])==(x,y):
        fail('Correction must specify a materially different position',code='unchanged_position')

    row_id = conn.execute(
        'INSERT INTO corrections (correction, sighting, old_revision, x, y, reason) VALUES (?, ?, ?, ?, ?, ?)',
        (correction, sighting, old_revision, x, y, reason,),
    ).lastrowid
    conn.execute('UPDATE corrections SET original_x=?,original_y=? WHERE correction=?',(observation['x'],observation['y'],correction))
    conn.execute('UPDATE sightings SET x=?,y=?,revision=revision+1 WHERE sighting=?',(x,y,sighting))
    recorded = one(
        conn,
        'SELECT correction, sighting, old_revision, x, y, reason FROM corrections WHERE rowid=?',
        (row_id,),
    )
    return {**dict(recorded), 'row_id': row_id}



def correction_record(conn, body, role):
    correction = text(body, 'correction')
    item = one(
        conn,
        'SELECT * FROM corrections WHERE correction=?',
        (correction,),
        'Unknown corrections reference',
    )

    return {
        **dict(item),
        'found': True,
    }



def correction_chain(conn, body, role):
    sighting = text(body, 'sighting')

    data = rows(
        conn,
        'SELECT correction,old_revision,x,y,state FROM corrections WHERE sighting=? ORDER BY old_revision  LIMIT 100',
        (sighting,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def corrected_tags(conn, body, role):
    coast = text(body, 'coast')

    data = rows(
        conn,
        'SELECT s.tag,s.coast,c.correction FROM sightings s JOIN corrections c USING(sighting) WHERE s.coast=? ORDER BY c.old_revision  LIMIT 100',
        (coast,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def current_corrections(conn, body, role):

    data = rows(
        conn,
        "SELECT correction,sighting,reason FROM corrections WHERE state='effective' ORDER BY sighting,old_revision  LIMIT 100",
        (),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def reverted_coast_points(conn, body, role):
    coast = text(body, 'coast')

    data = rows(
        conn,
        "SELECT c.correction,s.tag,c.original_x,c.original_y FROM corrections c JOIN sightings s USING(sighting) WHERE s.coast=? AND c.state='reverted' ORDER BY c.correction  LIMIT 100",
        (coast,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def location_shifts(conn, body, role):
    sighting = text(body, 'sighting')

    data = rows(
        conn,
        'SELECT correction,x-original_x dx,y-original_y dy FROM corrections WHERE sighting=? ORDER BY old_revision  LIMIT 100',
        (sighting,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



from domain.coast import assert_coordinates


def undo_adjustment(conn,body,role):
    update=correction_record(conn,body,role)
    current=one(conn,'SELECT * FROM sightings WHERE sighting=?',(update['sighting'],))
    if update['state']!='effective' or update['old_revision']+1!=current['revision']:
        fail('Revert only the current correction',code='non_head_revision')
    assert_coordinates(conn,current['coast'],update['original_x'],update['original_y'])
    conn.execute("UPDATE corrections SET state='reverted',rev=rev+1 WHERE correction=?",(update['correction'],))
    conn.execute('UPDATE sightings SET x=?,y=?,revision=revision+1 WHERE sighting=?',(update['original_x'],update['original_y'],update['sighting']))
    return correction_record(conn,body,role)
