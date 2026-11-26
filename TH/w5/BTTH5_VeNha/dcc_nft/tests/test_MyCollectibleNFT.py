import json

import ape
from conftest import BASE_URL, CHARACTERS

ZERO = "0x0000000000000000000000000000000000000000"


# ---------------- Khoi tao ----------------
def test_init(nft, minter):
    assert nft.name() == "Digital Character Collection"
    assert nft.symbol() == "DCC"
    assert nft.minter() == minter
    assert nft.baseURL() == BASE_URL
    assert nft.totalSupply() == 0
    # ERC-165: ho tro ERC-165, ERC-721, ERC-721 Metadata
    assert nft.supportsInterface("0x01ffc9a7")
    assert nft.supportsInterface("0x80ac58cd")
    assert nft.supportsInterface("0x5b5e139f")
    assert not nft.supportsInterface("0xffffffff")


# ---------------- 1. Tao nhan vat moi ----------------
def test_mint_character(nft, minter, player1):
    receipt = nft.mint(player1, 1, "Cyber Warrior", "Một chiến binh số thiện chiến.", sender=minter)
    # tao owner
    assert nft.ownerOf(1) == player1
    assert nft.balanceOf(player1) == 1
    assert nft.totalSupply() == 1
    # luu name & description
    assert nft.characterName(1) == "Cyber Warrior"
    assert nft.characterDescription(1) == "Một chiến binh số thiện chiến."
    # su kien Transfer (tu 0x0) va Minted
    transfer = list(receipt.decode_logs(nft.Transfer))[0]
    assert transfer._from == ZERO and transfer._to == player1 and transfer._tokenId == 1
    minted = list(receipt.decode_logs(nft.Minted))[0]
    assert minted._to == player1 and minted._tokenId == 1 and minted._name == "Cyber Warrior"


def test_mint_rules_fail(nft, minter, player1, characters):
    with ape.reverts("chi minter duoc tao nhan vat"):
        nft.mint(player1, 10, "Hacker", "...", sender=player1)
    with ape.reverts("token da ton tai"):            # moi NFT la duy nhat
        nft.mint(player1, 1, "Fake Warrior", "...", sender=minter)
    with ape.reverts("ten nhan vat rong"):
        nft.mint(player1, 11, "", "...", sender=minter)
    with ape.reverts():                               # khong mint cho dia chi 0
        nft.mint(ZERO, 12, "Ghost", "...", sender=minter)


# ---------------- 2. Kiem tra metadata ----------------
def test_tokenURI_metadata(nft, characters):
    for token_id, name, desc in characters:
        uri = nft.tokenURI(token_id)
        meta = json.loads(uri)                        # phai la JSON hop le
        assert meta == {
            "name": name,
            "description": desc,
            "image": f"{BASE_URL}{token_id}.png",
        }


def test_tokenURI_nonexistent_fail(nft, characters):
    with ape.reverts("token khong ton tai"):
        nft.tokenURI(99)


def test_setBaseURL(nft, minter, player1, characters):
    with ape.reverts():
        nft.setBaseURL("http://evil.example/", sender=player1)
    nft.setBaseURL("https://cdn.dcc-game.vn/avatars/", sender=minter)
    assert json.loads(nft.tokenURI(2))["image"] == "https://cdn.dcc-game.vn/avatars/2.png"


# ---------------- 3. Chuyen nhuong nhan vat ----------------
def test_transfer_character(nft, player1, player2, characters):
    receipt = nft.transferFrom(player1, player2, 1, sender=player1)
    assert nft.ownerOf(1) == player2
    assert nft.balanceOf(player1) == 3
    assert nft.balanceOf(player2) == 1
    log = list(receipt.decode_logs(nft.Transfer))[0]
    assert log._from == player1 and log._to == player2 and log._tokenId == 1
    # metadata di theo NFT, khong doi khi doi chu
    assert json.loads(nft.tokenURI(1))["name"] == "Cyber Warrior"
    # player2 khong the lay NFT con lai cua player1
    with ape.reverts("khong co quyen chuyen"):
        nft.transferFrom(player1, player2, 2, sender=player2)
    with ape.reverts("khong chuyen den dia chi 0"):
        nft.transferFrom(player1, ZERO, 2, sender=player1)


def test_safeTransferFrom(nft, project, minter, player1, player2, characters):
    # den vi ca nhan (EOA)
    nft.safeTransferFrom(player1, player2, 1, sender=player1)
    assert nft.ownerOf(1) == player2
    # den smart contract co ho tro onERC721Received
    good = minter.deploy(project.NFTReceiverMock, True)
    nft.safeTransferFrom(player1, good, 2, b"profile-slot-1", sender=player1)
    assert nft.ownerOf(2) == good
    assert good.lastTokenId() == 2 and good.lastData() == b"profile-slot-1"
    # den smart contract tu choi -> revert, NFT khong bi mat
    bad = minter.deploy(project.NFTReceiverMock, False)
    with ape.reverts():
        nft.safeTransferFrom(player1, bad, 3, sender=player1)
    assert nft.ownerOf(3) == player1


# ---------------- 4. Uy quyen va chuyen nhuong ----------------
def test_approve_and_transfer(nft, player1, player2, player3, characters):
    assert nft.getApproved(3) == ZERO
    receipt = nft.approve(player2, 3, sender=player1)          # chu nhan uy quyen
    assert nft.getApproved(3) == player2
    log = list(receipt.decode_logs(nft.Approval))[0]
    assert log._owner == player1 and log._approved == player2 and log._tokenId == 3
    # uy quyen chi cho NFT #3
    with ape.reverts("khong co quyen chuyen"):
        nft.transferFrom(player1, player3, 4, sender=player2)
    # nguoi duoc uy quyen chuyen NFT qua transferFrom
    nft.transferFrom(player1, player3, 3, sender=player2)
    assert nft.ownerOf(3) == player3
    assert nft.getApproved(3) == ZERO                           # uy quyen bi xoa sau khi chuyen
    # nguoi khong phai chu thi khong approve duoc
    with ape.reverts("khong co quyen approve"):
        nft.approve(player3, 4, sender=player2)


def test_setApprovalForAll(nft, player1, player2, player3, characters):
    receipt = nft.setApprovalForAll(player2, True, sender=player1)   # VD: san giao dich
    assert nft.isApprovedForAll(player1, player2)
    log = list(receipt.decode_logs(nft.ApprovalForAll))[0]
    assert log._owner == player1 and log._operator == player2 and log._approved
    for token_id in (1, 2):
        nft.transferFrom(player1, player3, token_id, sender=player2)
        assert nft.ownerOf(token_id) == player3
    nft.setApprovalForAll(player2, False, sender=player1)            # thu hoi
    with ape.reverts("khong co quyen chuyen"):
        nft.transferFrom(player1, player3, 4, sender=player2)


# ---------------- 5. Huy nhan vat ----------------
def test_burn(nft, player1, characters):
    receipt = nft.burn(4, sender=player1)
    # dua token ve 0x0 (khong con chu so huu)
    with ape.reverts("token khong ton tai"):
        nft.ownerOf(4)
    assert nft.balanceOf(player1) == 3
    assert nft.totalSupply() == 3
    # xoa name & description
    assert nft.characterName(4) == ""
    assert nft.characterDescription(4) == ""
    with ape.reverts("token khong ton tai"):
        nft.tokenURI(4)
    # phat su kien Transfer(owner -> 0x0)
    log = list(receipt.decode_logs(nft.Transfer))[0]
    assert log._from == player1 and log._to == ZERO and log._tokenId == 4


def test_burn_permission(nft, minter, player1, player2, characters):
    with ape.reverts("khong co quyen huy"):          # nguoi la khong huy duoc
        nft.burn(1, sender=player2)
    with ape.reverts("khong co quyen huy"):          # minter cung khong huy duoc NFT cua nguoi choi
        nft.burn(1, sender=minter)
    # nguoi duoc chu nhan uy quyen thi huy duoc
    nft.approve(player2, 1, sender=player1)
    nft.burn(1, sender=player2)
    assert nft.balanceOf(player1) == 3
    # ID da huy co the duoc minter tao lai thanh nhan vat moi
    nft.mint(player2, 1, "Cyber Warrior II", "Phiên bản mới.", sender=minter)
    assert nft.ownerOf(1) == player2
