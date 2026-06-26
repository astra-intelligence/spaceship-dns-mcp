#!/usr/bin/env python3
"""Spaceship DNS MCP Server"""
import os, json, urllib.request, urllib.error, sys
from mcp.server.fastmcp import FastMCP

KEY=os.environ.get("SPACESHIP_API_KEY", "")
SECRET=os.environ.get("SPACESHIP_API_SECRET", "")
API_BASE="https://spaceship.dev/api/v1"

if not KEY or not SECRET: print("Missing creds",file=sys.stderr); sys.exit(1)
mcp=FastMCP("spaceship-dns",host="0.0.0.0",port=8021)

def _api(m,p,d=None):
  url=API_BASE+p
  r=urllib.request.Request(url,data=json.dumps(d).encode()if d else None,method=m)
  for k,v in [("X-API-Key",KEY),("X-API-Secret",SECRET),("Content-Type","application/json"),("User-Agent","spaceship-dns-mcp/1.0")]: r.add_header(k,v)
  try:
    with urllib.request.urlopen(r,timeout=30)as x: return x.status,x.read().decode()
  except urllib.error.HTTPError as e: return e.code,e.read().decode()

@mcp.tool()
def list_domains():
  s,b=_api("GET","/domains?take=50&skip=0")
  if s==200:
    d=json.loads(b)
    items=d.get("items",d if isinstance(d,list)else[])
    return json.dumps({"ok":True,"domains":items,"count":len(items)})
  return json.dumps({"ok":False,"code":s,"error":b})

@mcp.tool()
def get_domain_info(domain:str):
  s,b=_api("GET","/domains/"+domain)
  return json.dumps({"ok":s==200,"data":json.loads(b)if s==200 else b,"code":s})

@mcp.tool()
def list_dns_records(domain:str):
  s,b=_api("GET","/domains/"+domain+"/dns/records")
  return json.dumps({"ok":s==200,"records":json.loads(b)if s==200 else b,"code":s})

@mcp.tool()
def add_dns_record(domain:str,type:str,name:str,value:str,ttl:int=600):
  s,b=_api("POST","/domains/"+domain+"/dns/records",{"type":type.upper(),"name":name,"value":value,"ttl":ttl})
  return json.dumps({"ok":s in(200,201),"message":"Added "+type.upper()+" "+name if s in(200,201)else b,"code":s})

@mcp.tool()
def delete_dns_records(domain:str,type:str,name:str):
  s,b=_api("DELETE","/domains/"+domain+"/dns/records/"+type.upper()+"/"+name)
  return json.dumps({"ok":s==200,"message":"Deleted "+type.upper()+" "+name if s==200 else b,"code":s})

if __name__=="__main__":
  mode=sys.argv[1]if len(sys.argv)>1 else "sse"
  print("Starting server on http://0.0.0.0:8021",file=sys.stderr)
  mcp.run(transport=mode)
