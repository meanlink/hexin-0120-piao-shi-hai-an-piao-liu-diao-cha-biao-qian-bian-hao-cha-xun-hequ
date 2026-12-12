"""漂流标物签和材质。"""
from domain.inputs import fail, integer, one, rows, text


def issue_tag(conn, body, role):
    tag = text(body, 'tag')
    coast = text(body, 'coast')
    material = text(body, 'material')
    batch = text(body, 'batch')
    pattern = text(body, 'pattern')
    if material not in ('polymer','wood','paper'):
        fail('Record a known label material',400,'bad_marker_material')
    if one(conn,'SELECT policy FROM coasts WHERE coast=?',(coast,))['policy']!='survey':
        fail('Wait for the survey to reopen',code='coast_offline')

    row_id = conn.execute(
        'INSERT INTO tags (tag, coast, material, batch, pattern) VALUES (?, ?, ?, ?, ?)',
        (tag, coast, material, batch, pattern,),
    ).lastrowid

    recorded = one(
        conn,
        'SELECT tag, coast, material, batch, pattern FROM tags WHERE rowid=?',
        (row_id,),
    )
    return {**dict(recorded), 'row_id': row_id}



def tag_record(conn, body, role):
    tag = text(body, 'tag')
    item = one(
        conn,
        'SELECT * FROM tags WHERE tag=?',
        (tag,),
        'Unknown tags reference',
    )

    return {
        **dict(item),
        'found': True,
    }



def coast_inventory(conn, body, role):
    coast = text(body, 'coast')

    data = rows(
        conn,
        'SELECT tag,material,batch,serial FROM tags WHERE coast=? ORDER BY batch,tag  LIMIT 100',
        (coast,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def batch_catalog(conn, body, role):
    batch = text(body, 'batch')

    data = rows(
        conn,
        'SELECT tag,pattern,coast FROM tags WHERE batch=? ORDER BY pattern,tag  LIMIT 100',
        (batch,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def visible_physical_patterns(conn, body, role):
    coast = text(body, 'coast')
    mark = text(body, 'mark')

    data = rows(
        conn,
        'SELECT tag,pattern,batch FROM tags WHERE coast=? AND instr(lower(pattern),lower(?))>0 ORDER BY tag  LIMIT 100',
        (coast, mark,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def tag_materials(conn, body, role):
    coast = text(body, 'coast')

    data = rows(
        conn,
        'SELECT material,count(*) tags FROM tags WHERE coast=? GROUP BY material ORDER BY material  LIMIT 100',
        (coast,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def scrapped_markers(conn, body, role):
    coast = text(body, 'coast')

    data = rows(
        conn,
        "SELECT tag,batch,serial FROM tags WHERE coast=? AND state='scrapped' ORDER BY tag  LIMIT 100",
        (coast,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def register_by_material(conn, body, role):
    material = text(body, 'material')

    data = rows(
        conn,
        'SELECT tag,coast,batch FROM tags WHERE material=? ORDER BY coast,tag  LIMIT 100',
        (material,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def scrap_tag(conn, body, role):
    tag = text(body, 'tag')
    expected_revision = integer(body, 'revision', 1)
    previous = one(
        conn,
        'SELECT * FROM tags WHERE tag=?',
        (tag,),
    )
    if previous['state'] != 'listed':
        fail('Current business state does not support this change', code='wrong_state')
    if previous['serial'] != expected_revision:
        fail('A newer business revision is already present', code='stale_revision')

    conn.execute(
        'UPDATE tags SET state=?, serial=serial+1 WHERE tag=?',
        ('scrapped', tag),
    )

    return dict(one(
        conn,
        'SELECT tag, state, serial FROM tags WHERE tag=?',
        (tag,),
    ))




def live(conn,tag,coast):
    item=one(conn,'SELECT * FROM tags WHERE tag=?',(tag,))
    if item['coast']!=coast or item['state']!='listed':
        fail('Tag is not live in the selected survey area',code='inactive_tag')
    return item
