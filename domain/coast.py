"""海岸扇区版本。"""
from domain.inputs import fail, integer, one, rows, text


def survey_coast(conn, body, role):
    coast = text(body, 'coast')
    sector = text(body, 'sector')
    west = integer(body, 'west', -300,300)
    east = integer(body, 'east', -300,300)
    low = integer(body, 'low', -300,300)
    high = integer(body, 'high', -300,300)
    daily_limit = integer(body, 'daily_limit', 1,10000)
    if west>=east or low>=high:
        fail('Survey extent needs positive width and height',400,'invalid_extent')

    row_id = conn.execute(
        'INSERT INTO coasts (coast, sector, west, east, low, high, daily_limit) VALUES (?, ?, ?, ?, ?, ?, ?)',
        (coast, sector, west, east, low, high, daily_limit,),
    ).lastrowid

    recorded = one(
        conn,
        'SELECT coast, sector, west, east, low, high, daily_limit FROM coasts WHERE rowid=?',
        (row_id,),
    )
    return {**dict(recorded), 'row_id': row_id}



def coast_record(conn, body, role):
    coast = text(body, 'coast')
    item = one(
        conn,
        'SELECT * FROM coasts WHERE coast=?',
        (coast,),
        'Unknown coasts reference',
    )

    return {
        **dict(item),
        'found': True,
    }



def sector_grid(conn, body, role):
    sector = text(body, 'sector')

    data = rows(
        conn,
        'SELECT coast,west,east,low,high FROM coasts WHERE sector=? ORDER BY coast  LIMIT 100',
        (sector,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def area_roster(conn, body, role):
    sector = text(body, 'sector')

    data = rows(
        conn,
        'SELECT coast,(east-west)*(high-low) surface FROM coasts WHERE sector=? ORDER BY surface,coast  LIMIT 100',
        (sector,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def regional_quota(conn, body, role):
    sector = text(body, 'sector')

    data = rows(
        conn,
        'SELECT sector,sum(daily_limit) quota FROM coasts WHERE sector=? GROUP BY sector  LIMIT 100',
        (sector,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def survey_blocks(conn, body, role):
    sector = text(body, 'sector')

    data = rows(
        conn,
        "SELECT coast,revision,policy FROM coasts WHERE sector=? AND policy='suspended' ORDER BY coast  LIMIT 100",
        (sector,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def containing_grids(conn, body, role):
    left = integer(body, 'left', -300,300)
    right = integer(body, 'right', -300,300)
    down = integer(body, 'down', -300,300)
    up = integer(body, 'up', -300,300)

    data = rows(
        conn,
        'SELECT coast,sector FROM coasts WHERE west<=? AND east>=? AND low<=? AND high>=? ORDER BY coast  LIMIT 100',
        (left, right, down, up,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def packwide_coast(conn, body, role):
    width = integer(body, 'width', 1,600)

    data = rows(
        conn,
        'SELECT coast,west,east FROM coasts WHERE east-west>=? ORDER BY east-west,coast  LIMIT 100',
        (width,),
    )
    return {
        'records': data,
        'count': len(data),
        'truncated': len(data) == 100,
    }



def suspend_survey(conn, body, role):
    coast = text(body, 'coast')
    expected_revision = integer(body, 'revision', 1)
    previous = one(
        conn,
        'SELECT * FROM coasts WHERE coast=?',
        (coast,),
    )
    if previous['policy'] != 'survey':
        fail('Current business state does not support this change', code='wrong_state')
    if previous['revision'] != expected_revision:
        fail('A newer business revision is already present', code='stale_revision')

    conn.execute(
        'UPDATE coasts SET policy=?, revision=revision+1 WHERE coast=?',
        ('suspended', coast),
    )

    return dict(one(
        conn,
        'SELECT coast, policy, revision FROM coasts WHERE coast=?',
        (coast,),
    ))




def assert_coordinates(conn,coast,x,y):
    grid=one(conn,'SELECT * FROM coasts WHERE coast=?',(coast,))
    if grid['policy']!='survey' or not grid['west']<=x<=grid['east'] or not grid['low']<=y<=grid['high']:
        fail('Observation exceeds the surveyed coast raster',code='invalid_grid')
    return grid
