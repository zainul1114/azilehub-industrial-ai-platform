from pathlib import Path
import secrets,json
root=Path(__file__).resolve().parents[1]
if (root/'.env').exists(): raise SystemExit('Existing .env; refusing to overwrite')
(root/'.env').write_text('POSTGRES_PASSWORD='+secrets.token_hex(24)+'\nKEYCLOAK_ADMIN_PASSWORD='+secrets.token_hex(24)+'\nLITELLM_MASTER_KEY=sk-'+secrets.token_hex(24)+'\nMODEL=Qwen/Qwen2.5-1.5B-Instruct\n')
secret=secrets.token_hex(32); p=root/'config/realm.json'; r=json.loads((root/'config/realm.json.example').read_text()); r['clients'][0]['secret']=secret; p.write_text(json.dumps(r,indent=2)); p=root/'config/streamlit.toml'; p.write_text((root/'config/streamlit.toml.example').read_text().replace('cookie_secret = "replace-me"','cookie_secret = "'+secrets.token_hex(32)+'"').replace('client_secret = "replace-me"','client_secret = "'+secret+'"')); (root/'.env').chmod(0o600); p.chmod(0o600)
