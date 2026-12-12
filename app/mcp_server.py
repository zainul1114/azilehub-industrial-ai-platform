import sys,os
from fastmcp import FastMCP
from sqlalchemy import create_engine,text
m=FastMCP(sys.argv[1],host='0.0.0.0',port=8000)
if sys.argv[1]=='documentation':
    @m.tool
    def platform_documentation()->str:
        return 'OEE = availability × performance × quality. Models are synthetic demonstrations; no equipment control.'
else:
    @m.tool
    def plant_summary()->dict:
        with create_engine(os.environ['DATABASE_URL']).connect() as c:
            return dict(c.execute(text('SELECT avg(oee) AS oee, avg(energy) AS energy, avg(rul) AS rul FROM sensor_demo')).mappings().one())
m.run(transport='streamable-http')
