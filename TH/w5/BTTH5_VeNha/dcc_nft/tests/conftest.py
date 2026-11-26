import pytest

BASE_URL = "http://127.0.0.1:8765/nft-assets/"

# 4 nhan vat mau cua bo suu tap DCC: (token_id, name, description)
CHARACTERS = [
    (1, "Cyber Warrior", "Một chiến binh số có khả năng phá mã CRY-128."),
    (2, "Data Wizard", "Pháp sư dữ liệu, biến dữ liệu thô thành tri thức."),
    (3, "AI Explorer", "Nhà thám hiểm trí tuệ nhân tạo, luôn học hỏi điều mới."),
    (4, "Blockchain Guardian", "Người bảo vệ sổ cái, không ai sửa được lịch sử."),
]


@pytest.fixture
def minter(accounts):
    return accounts[0]          # cong ty game - nguoi trien khai contract


@pytest.fixture
def player1(accounts):
    return accounts[1]


@pytest.fixture
def player2(accounts):
    return accounts[2]


@pytest.fixture
def player3(accounts):
    return accounts[3]


@pytest.fixture
def nft(minter, project):
    return minter.deploy(project.MyCollectibleNFT, BASE_URL)


@pytest.fixture
def characters(nft, minter, player1):
    """Minter tao 4 nhan vat va giao cho player1."""
    for token_id, name, desc in CHARACTERS:
        nft.mint(player1, token_id, name, desc, sender=minter)
    return CHARACTERS
