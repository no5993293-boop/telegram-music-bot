"""Sudo / Blacklist / Global-ban / Admin-only mode."""
from pyrogram.types import Message

from MusicBot import app
from MusicBot.helpers.filters import command, sudo_only, owner_only
from MusicBot.database import sudo, blacklist, settings as db_settings


def _parse_id(m: Message) -> int | None:
    if m.reply_to_message and m.reply_to_message.from_user:
        return m.reply_to_message.from_user.id
    if len(m.command) >= 2 and m.command[1].lstrip("-").isdigit():
        return int(m.command[1])
    return None


# ---------- SUDO ----------
@app.on_message(command(["sudo"]) & owner_only)
async def _sudo(_, m: Message):
    if len(m.command) < 2:
        return await m.reply_text("Usage: `/sudo <add|del|list> [user_id]`")
    action = m.command[1].lower()

    if action == "list":
        ids = await sudo.list_sudo()
        return await m.reply_text(
            "👑 **Sudo users:**\n" + ("\n".join(f"`{i}`" for i in ids) or "None")
        )

    uid = _parse_id(m) if len(m.command) > 2 else (
        m.reply_to_message.from_user.id if m.reply_to_message else None
    )
    # allow /sudo add <id>
    if uid is None and len(m.command) >= 3 and m.command[2].lstrip("-").isdigit():
        uid = int(m.command[2])
    if uid is None:
        return await m.reply_text("Provide a user id or reply to a user.")

    if action == "add":
        ok = await sudo.add_sudo(uid)
        await m.reply_text("✅ Added." if ok else "Already sudo.")
    elif action == "del":
        ok = await sudo.remove_sudo(uid)
        await m.reply_text("🗑 Removed." if ok else "Not sudo.")
    else:
        await m.reply_text("Unknown sub-command.")


# ---------- BLACKLIST CHAT ----------
@app.on_message(command(["blchat"]) & sudo_only)
async def _blchat(_, m: Message):
    if len(m.command) < 2:
        return await m.reply_text("Usage: `/blchat <add|del|list> [chat_id]`")
    action = m.command[1].lower()

    if action == "list":
        ids = await blacklist.list_blacklisted()
        return await m.reply_text(
            "🚫 **Blacklisted chats:**\n" + ("\n".join(f"`{i}`" for i in ids) or "None")
        )
    cid = m.chat.id
    if len(m.command) >= 3 and m.command[2].lstrip("-").isdigit():
        cid = int(m.command[2])

    if action == "add":
        ok = await blacklist.blacklist_chat(cid)
        await m.reply_text("✅ Blacklisted." if ok else "Already blacklisted.")
    elif action == "del":
        ok = await blacklist.unblacklist_chat(cid)
        await m.reply_text("🗑 Removed." if ok else "Not blacklisted.")
    else:
        await m.reply_text("Unknown sub-command.")


# ---------- GBAN ----------
@app.on_message(command(["gban"]) & sudo_only)
async def _gban(_, m: Message):
    uid = _parse_id(m)
    if uid is None:
        return await m.reply_text("Reply to a user or pass user id.")
    reason = " ".join(m.command[2:]) if len(m.command) > 2 else ""
    ok = await blacklist.gban_user(uid, reason)
    await m.reply_text("🌍 Globally banned." if ok else "Already gbanned.")


@app.on_message(command(["ungban"]) & sudo_only)
async def _ungban(_, m: Message):
    uid = _parse_id(m)
    if uid is None:
        return await m.reply_text("Reply to a user or pass user id.")
    ok = await blacklist.ungban_user(uid)
    await m.reply_text("🌍 Ungbanned." if ok else "Not gbanned.")


# ---------- ADMIN-ONLY MODE ----------
@app.on_message(command(["adminonly"]))
async def _adminonly(_, m: Message):
    from MusicBot.utils.permissions import is_admin
    if m.chat.type == m.chat.type.PRIVATE:
        return await m.reply_text("Group only.")
    if not await is_admin(m.chat.id, m.from_user.id):
        return await m.reply_text("🛡 Admins only.")
    if len(m.command) < 2 or m.command[1].lower() not in ("on", "off"):
        s = await db_settings.get_settings(m.chat.id)
        return await m.reply_text(
            f"🛡 Admin-only mode: **{'ON' if s['admin_only'] else 'OFF'}**\n"
            "Usage: `/adminonly on|off`"
        )
    val = m.command[1].lower() == "on"
    await db_settings.set_setting(m.chat.id, "admin_only", val)
    await m.reply_text(f"✅ Admin-only mode: **{'ON' if val else 'OFF'}**")
