#!/usr/bin/env python3.13
import json
import os
import sys
from pathlib import Path

try:
  import curses
except ImportError:
  print("Error: curses module not available")
  sys.exit(1)

CLAUDE_FILE=Path.home()/".claude.json"
TOGGLED_FILE=Path.home()/".claude-toggled.json"

def init_files():
  if not CLAUDE_FILE.exists():
    CLAUDE_FILE.write_text('{"mcpServers":{}}\n')
  if not TOGGLED_FILE.exists():
    TOGGLED_FILE.write_text('{"mcpServers":{}}\n')

def load_json(path):
  with open(path) as f:
    return json.load(f)

def save_json(path,data):
  with open(path,"w") as f:
    json.dump(data,f,indent=2)
    f.write("\n")

def get_all_servers():
  claude_data=load_json(CLAUDE_FILE)
  toggled_data=load_json(TOGGLED_FILE)
  active=claude_data.get("mcpServers",{})
  toggled=toggled_data.get("mcpServers",{})
  servers=[]
  for name in active:
    servers.append({"name":name,"active":True,"config":active[name]})
  for name in toggled:
    servers.append({"name":name,"active":False,"config":toggled[name]})
  return sorted(servers,key=lambda x:x["name"].lower())

def toggle_server(server):
  claude_data=load_json(CLAUDE_FILE)
  toggled_data=load_json(TOGGLED_FILE)
  if "mcpServers" not in claude_data:
    claude_data["mcpServers"]={}
  if "mcpServers" not in toggled_data:
    toggled_data["mcpServers"]={}
  name=server["name"]
  if server["active"]:
    toggled_data["mcpServers"][name]=claude_data["mcpServers"][name]
    del claude_data["mcpServers"][name]
  else:
    claude_data["mcpServers"][name]=toggled_data["mcpServers"][name]
    del toggled_data["mcpServers"][name]
  save_json(CLAUDE_FILE,claude_data)
  save_json(TOGGLED_FILE,toggled_data)

def draw_menu(stdscr,selected,servers):
  stdscr.clear()
  height,width=stdscr.getmaxyx()
  title="MCP Server Toggle Manager"
  subtitle="↑/↓: Navigate  │  SPACE: Toggle  │  q: Quit"
  try:
    stdscr.addstr(0,max(0,(width-len(title))//2),title,curses.A_BOLD)
    stdscr.addstr(1,max(0,(width-len(subtitle))//2),subtitle,curses.color_pair(3))
    stdscr.addstr(2,0,"─"*min(width-1,80))
  except:
    pass
  if not servers:
    try:
      stdscr.addstr(4,2,"No MCP servers found in either file.",curses.color_pair(3))
      stdscr.addstr(5,2,"Add servers to ~/.claude.json to get started.")
    except:
      pass
  else:
    start_row=4
    for i,server in enumerate(servers):
      if start_row+i>=height-1:
        break
      name=server["name"]
      active=server["active"]
      status="✓" if active else " "
      color=2 if active else 1
      if i==selected:
        try:
          stdscr.addstr(start_row+i,2,"→",curses.color_pair(4)|curses.A_BOLD)
          stdscr.addstr(start_row+i,4,f"[{status}]",curses.color_pair(color)|curses.A_BOLD)
          stdscr.addstr(start_row+i,8,name,curses.A_BOLD)
        except:
          pass
      else:
        try:
          stdscr.addstr(start_row+i,2," ")
          stdscr.addstr(start_row+i,4,f"[{status}]",curses.color_pair(color))
          stdscr.addstr(start_row+i,8,name)
        except:
          pass
  try:
    stdscr.addstr(height-1,0,"─"*min(width-1,80),curses.color_pair(3))
  except:
    pass
  stdscr.refresh()

def main(stdscr):
  curses.curs_set(0)
  curses.init_pair(1,curses.COLOR_RED,curses.COLOR_BLACK)
  curses.init_pair(2,curses.COLOR_GREEN,curses.COLOR_BLACK)
  curses.init_pair(3,curses.COLOR_CYAN,curses.COLOR_BLACK)
  curses.init_pair(4,curses.COLOR_YELLOW,curses.COLOR_BLACK)
  init_files()
  selected=0
  while True:
    servers=get_all_servers()
    if selected>=len(servers) and servers:
      selected=len(servers)-1
    if selected<0:
      selected=0
    draw_menu(stdscr,selected,servers)
    key=stdscr.getch()
    if key==curses.KEY_UP and selected>0:
      selected-=1
    elif key==curses.KEY_DOWN and selected<len(servers)-1:
      selected+=1
    elif key==ord(' ') and servers:
      toggle_server(servers[selected])
    elif key==ord('q') or key==ord('Q'):
      break

if __name__=="__main__":
  try:
    curses.wrapper(main)
  except KeyboardInterrupt:
    pass
  print("Goodbye!")
