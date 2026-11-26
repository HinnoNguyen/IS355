"""Kich ban demo DCC tren mang test cuc bo cua Ape.

Can bat may chu anh truoc (trong thu muc dcc_nft):
    python -m http.server 8765 --bind 127.0.0.1
Chay:
    ape run demo_dcc
"""
import html
import json
from pathlib import Path

import requests
from ape import accounts, project
from ape.exceptions import ContractLogicError

BASE_URL = "http://127.0.0.1:8765/nft-assets/"
CHARACTERS = [
    (1, "Cyber Warrior", "Một chiến binh số có khả năng phá mã CRY-128."),
    (2, "Data Wizard", "Pháp sư dữ liệu, biến dữ liệu thô thành tri thức."),
    (3, "AI Explorer", "Nhà thám hiểm trí tuệ nhân tạo, luôn học hỏi điều mới."),
    (4, "Blockchain Guardian", "Người bảo vệ sổ cái, không ai sửa được lịch sử."),
]
PROFILE = Path(__file__).resolve().parent.parent / "profile.html"


def short(addr):
    return f"{str(addr)[:6]}...{str(addr)[-4:]}"


def main():
    minter, p1, p2, p3 = accounts.test_accounts[0:4]
    names = {a.address: n for a, n in ((minter, "minter"), (p1, "player1"), (p2, "player2"), (p3, "player3"))}

    nft = minter.deploy(project.MyCollectibleNFT, BASE_URL)
    print(f"\n[1] Deploy {nft.name()} ({nft.symbol()}) tai {nft.address}")

    print("\n[2] Minter tao 4 nhan vat")
    owners = {1: p1, 2: p1, 3: p2, 4: p2}
    for token_id, name, desc in CHARACTERS:
        r = nft.mint(owners[token_id], token_id, name, desc, sender=minter)
        ev = list(r.decode_logs(nft.Minted))[0]
        print(f"   Minted #{ev._tokenId} '{ev._name}' -> {names[owners[token_id].address]}")

    print("\n[3] tokenURI tra ve JSON metadata + kiem tra anh tren may chu")
    for token_id, *_ in CHARACTERS:
        meta = json.loads(nft.tokenURI(token_id))
        res = requests.get(meta["image"], timeout=5)
        print(f"   #{token_id}: {json.dumps(meta, ensure_ascii=False)}")
        print(f"       GET image -> HTTP {res.status_code}, {res.headers.get('Content-Type')}, {len(res.content)} bytes")

    print("\n[4] Chuyen nhuong: player1 chuyen #2 cho player2")
    nft.transferFrom(p1, p2, 2, sender=p1)
    print(f"   ownerOf(2) = {names[nft.ownerOf(2)]}")

    print("\n[5] Uy quyen: player2 approve #3 cho player3, player3 goi transferFrom")
    nft.approve(p3, 3, sender=p2)
    print(f"   getApproved(3) = {names[nft.getApproved(3)]}")
    nft.transferFrom(p2, p3, 3, sender=p3)
    print(f"   ownerOf(3) = {names[nft.ownerOf(3)]}, getApproved(3) = {nft.getApproved(3)}")
    try:
        nft.transferFrom.call(p1, p3, 1, sender=p3)   # eth_call: thu truoc, khong tao giao dich
    except ContractLogicError as e:
        print(f"   player3 lay #1 cua player1 -> revert: {e.message}")

    print("\n[6] Huy: player2 burn #4")
    r = nft.burn(4, sender=p2)
    ev = list(r.decode_logs(nft.Transfer))[0]
    print(f"   Transfer({names[ev._from]} -> {ev._to}, #{ev._tokenId}), name = '{nft.characterName(4)}'")
    try:
        nft.ownerOf(4)
    except ContractLogicError as e:
        print(f"   ownerOf(4) -> revert: {e.message}")

    print("\n[7] Trang thai cuoi")
    print(f"   totalSupply = {nft.totalSupply()}")
    collection = {}
    for token_id, *_ in CHARACTERS:
        try:
            owner = nft.ownerOf(token_id)
        except ContractLogicError:
            continue
        collection.setdefault(str(owner), []).append((token_id, json.loads(nft.tokenURI(token_id))))
    for acc in (p1, p2, p3):
        items = ", ".join(f"#{t} {m['name']}" for t, m in collection.get(acc.address, []))
        print(f"   {names[acc.address]} ({short(acc)}): balanceOf = {nft.balanceOf(acc)} | {items}")

    write_profile(nft, collection, names)
    print(f"\n   Da tao trang ho so nguoi choi tu metadata: {PROFILE.name}")


def write_profile(nft, collection, names):
    cards = []
    for acc, items in collection.items():
        avatars = "".join(
            f"""<div class="card"><img src="{html.escape(m['image'])}" alt="">
            <h3>#{t} {html.escape(m['name'])}</h3><p>{html.escape(m['description'])}</p>
            <code>{html.escape(m['image'])}</code></div>"""
            for t, m in items
        )
        cards.append(f"""<section><h2>{names[acc]} <span>{acc}</span></h2>
        <div class="grid">{avatars}</div></section>""")
    PROFILE.write_text(f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<title>DCC - Ho so nguoi choi</title><style>
body{{font-family:Segoe UI,Arial,sans-serif;background:#10131a;color:#e8ecf3;margin:0;padding:24px 32px}}
h1{{margin:0 0 4px}} .sub{{color:#8b95a7;margin:0 0 20px;font-size:14px}}
.players{{display:flex;gap:16px}} section{{background:#1a1f2b;border-radius:12px;padding:14px 16px}}
h2{{margin:0 0 10px;font-size:18px}} h2 span{{display:block;font-size:11px;color:#8b95a7;font-weight:400;margin-top:2px}}
.grid{{display:flex;gap:16px}} .card{{width:250px;background:#232a39;border-radius:10px;padding:10px}}
.card img{{width:100%;border-radius:8px}} .card h3{{margin:8px 0 4px;font-size:16px}}
.card p{{margin:0 0 6px;font-size:13px;color:#c5cbd6}} code{{font-size:11px;color:#7fd1c7}}
</style></head><body><h1>Digital Character Collection</h1>
<p class="sub">Contract {nft.address} — avatar hiển thị từ tokenURI() (JSON metadata on-chain)</p>
<div class="players">{''.join(cards)}</div></body></html>""", encoding="utf-8")
