# Instinct PC Bridge

Let your own Instinct agent run commands on your Windows PC, while you watch every one of them.

This is a small, readable Python script. It opens a local HTTP server on `127.0.0.1:8787`, and you decide when to expose it with a Cloudflare quick tunnel. Nothing runs unless you start it, and everything stops when you close the windows.

## What you need

1. Python 3.8+ for Windows, with `python` on your PATH.
2. cloudflared (free, from Cloudflare): download `cloudflared-windows-amd64.exe`, rename it to `cloudflared.exe`, and put it in this folder.
   https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe

## How to run it

1. Double-click `start_bridge.bat`. It prints a token. Copy it, and never share it.
2. Double-click `start_tunnel.bat`. It prints a link like `https://something-something.trycloudflare.com`.
3. Give that link and the token to your agent.

The agent then calls:

```
POST https://your-link.trycloudflare.com
Header:  X-Token: <your token>
Header:  Content-Type: application/json
Body:    {"cmd": "dir"}
```

and gets back `{"rc": 0, "out": "...", "err": "..."}`.

## What you can see

Every command the agent sends is printed in the bridge window and appended to `commands.log`. If you do not like what you see, close the window: the link dies immediately.

## Security, honestly

- Anyone with the link and the token can run commands as you. That is what the tool is for. Treat the token like a password.
- The tunnel link is temporary. Closing `start_tunnel.bat` ends it.
- Keep `token.txt` out of git. It is already in `.gitignore`.
- The bridge listens on `127.0.0.1` only. It is unreachable from the network until the tunnel is running.
- Do not run it on a machine you do not own or administer.

## Stop everything

Close both windows (the bridge and the tunnel). Done.

---

# جسر Instinct للكمبيوتر

ده سكربت بايثون صغير وواضح، بيخلي مساعد Instinct بتاعك ينفذ أوامر على جهازك وانت شايف كل أمر بيتنفذ.

## اللي محتاجه

1. بايثون 3.8 أو أحدث، ويكون python متسجل في الـPATH.
2. ملف cloudflared من كلاودفلير، نزله وغير اسمه لـcloudflared.exe وحطه في نفس الفولدر.

## طريقة التشغيل

1. شغل start_bridge.bat. هيطبعلك توكن، خده ومتشاركوش مع حد.
2. شغل start_tunnel.bat. هيطبعلك لينك مؤقت.
3. ابعت اللينك والتوكن للمساعد بتاعك.

## الأمان بصراحة

- أي حد معاه اللينك والتوكن يقدر ينفذ أوامر على جهازك. ده الغرض من الأداة، فخد بالك من التوكن زي الباسورد.
- اللينك مؤقت، وأول ما تقفل نافذة النفق بيقف.
- متحطش token.txt على جيت هاب، هو أصلاً في .gitignore.
- السكربت بيسمع على 127.0.0.1 بس، ومش بيتعرض على الشبكة غير لما تشغل النفق.

## القفل

اقفل النافذتين وخلاص.
