
from database.db import init_db
from sqlalchemy import inspect

engine, Session = init_db()
print(inspect(engine).get_table_names())