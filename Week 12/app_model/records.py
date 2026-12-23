import pandas as pd

def get_record_table(field):
    if field == "ai":
        return "ai_records"
    elif field == "cybersecurity":
        return "cybersecurity_records"
    elif field == "it":
        return "it_records"

def load_csv(conn, csv_path, field):
    df = pd.read_csv(csv_path)
    df.to_sql(get_record_table(field), conn, if_exists="replace", index=False)
    return len(df)


def get_columns(conn, field):
    cur = conn.cursor()
    table = get_record_table(field)
    cur.execute(f'SELECT * FROM "{table}" LIMIT 0')
    return [column[0] for column in cur.description]


def get_all_records(conn, field):
    table = get_record_table(field)
    return pd.read_sql(f'SELECT rowid AS row_id, * FROM "{table}"', conn)


def count_records(conn, field):
    cur = conn.cursor()
    cur.execute(f'SELECT COUNT(*) FROM "{get_record_table(field)}"')
    return cur.fetchone()[0]


def _check_column(conn, column, field):
    if column not in get_columns(conn, field):
        raise ValueError(f"Unknown column: {column}")


def search_records(conn, column, text, field):
    table = get_record_table(field)
    _check_column(conn, column, field)
    sql = f'SELECT rowid AS row_id, * FROM "{table}" WHERE "{column}" LIKE ?'
    return pd.read_sql(sql, conn, params=(f"%{text}%",))


def add_record(conn, values, field):
    table = get_record_table(field)
    for column in values:
        _check_column(conn, column, field)
    names = ", ".join(f'"{column}"' for column in values)
    marks = ", ".join("?" for _ in values)
    cur = conn.cursor()
    cur.execute(f'INSERT INTO "{table}" ({names}) VALUES ({marks})', tuple(values.values()))
    conn.commit()


def update_record(conn, row_id, column, value, field):
    table = get_record_table(field)
    _check_column(conn, column, field)
    cur = conn.cursor()
    cur.execute(f'UPDATE "{table}" SET "{column}" = ? WHERE rowid = ?', (value, row_id))
    conn.commit()
    return cur.rowcount


def delete_record(conn, row_id, field):
    cur = conn.cursor()
    cur.execute(
        f'DELETE FROM "{get_record_table(field)}" WHERE rowid = ?', (row_id,)
    )
    conn.commit()
    return cur.rowcount
