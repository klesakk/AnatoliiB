import re
p = "tg.py"
NAMES = {"load_emoji","em","strip_emoji","Btn","render","is_admin","_conn","migrate",
         "ensure_client","own","_limits","_set_limit","_open_rows","extract_mint","short",
         "sol_str","esc","amount_presets","pct_label","_load_json","_save_json","snipe_cfg",
         "copy_cfg","token_card","token_links","stats_block","kb_main","kb_back","kb_cancel",
         "notify_admin","_safe_send","ask_phrase","pick_wallet","preview_buy","sell_list",
         "monitor","startup_check","main","cmd_start","cmd_menu","cmd_import","cmd_emoji",
         "cmd_stats","cmd_adminwallets"}
PRE = ("screen_","cb_","st_")
PAT = re.compile(r"^(\s+)((?:async )?def (\w+)|@dp\.|if __name__)")
total = 0
while True:
    L = open(p, encoding="utf-8").read().split("\n")
    fixed = 0
    i = 0
    while i < len(L):
        m = PAT.match(L[i])
        if m:
            name = m.group(3) or ""
            if name in NAMES or name.startswith(PRE) or not name:
                n = len(m.group(1))
                j = i + 1
                while j < len(L) and (not L[j].strip() or len(L[j]) - len(L[j].lstrip()) > n):
                    j += 1
                L[i:j] = [l[n:] if l.startswith(" " * n) else l for l in L[i:j]]
                fixed += 1
                i = j
                continue
        i += 1
    open(p, "w", encoding="utf-8", newline="\n").write("\n".join(L))
    total += fixed
    if fixed == 0:
        break
print("blocks fixed:", total)
