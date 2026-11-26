from ape.exceptions import ContractLogicError
import pytest

def test_init(erc721_contract, deployer):
    assert "Hello NFT" == erc721_contract.name()
    assert "HEL" == erc721_contract.symbol()

def test_balanceOf(erc721_contract, deployer, mint_nfts):
    assert 5 == erc721_contract.balanceOf(deployer)

def test_ownerOf(erc721_contract, deployer, mint_nfts):
    for i in range(5):
        assert deployer == erc721_contract.ownerOf(i)

def test_transfer(erc721_contract, deployer, mint_nfts, accounts):
    user = accounts[1]
    nftId = 2
    assert 5 == erc721_contract.balanceOf(deployer)
    assert 0 == erc721_contract.balanceOf(user)
    assert deployer == erc721_contract.ownerOf(nftId)
    erc721_contract.transferFrom(deployer, user, nftId, sender=deployer)
    assert 4 == erc721_contract.balanceOf(deployer)
    assert 1 == erc721_contract.balanceOf(user)
    assert user == erc721_contract.ownerOf(nftId)
    # nguoi khong phai chu so huu / khong duoc uy quyen thi khong chuyen duoc
    with pytest.raises(ContractLogicError):
        erc721_contract.transferFrom(deployer, user, 3, sender=user)

def test_approve(erc721_contract, deployer, mint_nfts, accounts):
    user1 = accounts[1]
    user2 = accounts[2]
    nftId = 1
    # ban dau NFT #1 chua uy quyen cho ai
    assert erc721_contract.getApproved(nftId) == "0x0000000000000000000000000000000000000000"
    # user1 chua duoc uy quyen -> khong chuyen duoc NFT #1
    with pytest.raises(ContractLogicError):
        erc721_contract.transferFrom(deployer, user2, nftId, sender=user1)
    # deployer uy quyen NFT #1 cho user1, su kien Approval duoc phat
    receipt = erc721_contract.approve(user1, nftId, sender=deployer)
    assert erc721_contract.getApproved(nftId) == user1
    log = list(receipt.decode_logs(erc721_contract.Approval))[0]
    assert log._owner == deployer and log._approved == user1 and log._tokenId == nftId
    # uy quyen chi ap dung cho NFT #1, khong ap dung cho NFT #2
    with pytest.raises(ContractLogicError):
        erc721_contract.transferFrom(deployer, user2, 2, sender=user1)
    # user1 chuyen NFT #1 thay mat deployer sang user2
    erc721_contract.transferFrom(deployer, user2, nftId, sender=user1)
    assert erc721_contract.ownerOf(nftId) == user2
    assert erc721_contract.balanceOf(deployer) == 4
    assert erc721_contract.balanceOf(user2) == 1
    # sau khi chuyen, uy quyen cu bi xoa
    assert erc721_contract.getApproved(nftId) == "0x0000000000000000000000000000000000000000"
    # nguoi khong phai chu so huu thi khong the approve
    with pytest.raises(ContractLogicError):
        erc721_contract.approve(user1, 3, sender=user2)

def test_setApprovalForAll(erc721_contract, deployer, mint_nfts, accounts):
    user1 = accounts[1]
    user2 = accounts[2]
    assert not erc721_contract.isApprovedForAll(deployer, user1)
    # deployer uy quyen TAT CA NFT cho user1 (operator)
    receipt = erc721_contract.setApprovalForAll(user1, True, sender=deployer)
    assert erc721_contract.isApprovedForAll(deployer, user1)
    log = list(receipt.decode_logs(erc721_contract.ApprovalForAll))[0]
    assert log._owner == deployer and log._operator == user1 and log._approved
    # operator chuyen duoc moi NFT cua deployer
    for nftId in (0, 3, 4):
        erc721_contract.transferFrom(deployer, user2, nftId, sender=user1)
        assert erc721_contract.ownerOf(nftId) == user2
    assert erc721_contract.balanceOf(deployer) == 2
    assert erc721_contract.balanceOf(user2) == 3
    # operator cung co the approve NFT thay chu so huu
    erc721_contract.approve(user2, 1, sender=user1)
    assert erc721_contract.getApproved(1) == user2
    # thu hoi quyen operator -> user1 khong chuyen duoc nua
    erc721_contract.setApprovalForAll(user1, False, sender=deployer)
    assert not erc721_contract.isApprovedForAll(deployer, user1)
    with pytest.raises(ContractLogicError):
        erc721_contract.transferFrom(deployer, user2, 2, sender=user1)
    # khong the tu uy quyen cho chinh minh
    with pytest.raises(ContractLogicError):
        erc721_contract.setApprovalForAll(deployer, True, sender=deployer)


# ---- Test bo sung: ERC-165, mint/burn, tokenURI ----
def test_supportsInterface(erc721_contract):
    assert erc721_contract.supportsInterface("0x01ffc9a7")      # ERC-165
    assert erc721_contract.supportsInterface("0x80ac58cd")      # ERC-721
    assert not erc721_contract.supportsInterface("0xffffffff")

def test_mint_burn_tokenURI(erc721_contract, deployer, mint_nfts, accounts):
    assert erc721_contract.tokenURI(1) == "https://ethereum.org/developers/tutorials/1"
    with pytest.raises(ContractLogicError):                     # chi minter duoc mint
        erc721_contract.mint(accounts[1], 99, sender=accounts[1])
    with pytest.raises(ContractLogicError):                     # khong mint trung ID
        erc721_contract.mint(deployer, 0, sender=deployer)
    erc721_contract.burn(4, sender=deployer)
    assert erc721_contract.balanceOf(deployer) == 4
    with pytest.raises(ContractLogicError):                     # NFT da bi huy
        erc721_contract.ownerOf(4)
