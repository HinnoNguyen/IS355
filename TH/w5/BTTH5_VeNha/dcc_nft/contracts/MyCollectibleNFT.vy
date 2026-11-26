# @version ^0.4.3
# Digital Character Collection (DCC) - NFT nhan vat so theo chuan ERC-721
from ethereum.ercs import IERC165
from ethereum.ercs import IERC721

implements: IERC721
implements: IERC165

# ---------------- Su kien ----------------
event Transfer:
    _from: indexed(address)
    _to: indexed(address)
    _tokenId: indexed(uint256)

event Approval:
    _owner: indexed(address)
    _approved: indexed(address)
    _tokenId: indexed(uint256)

event ApprovalForAll:
    _owner: indexed(address)
    _operator: indexed(address)
    _approved: bool

# Su kien rieng: phat khi minter tao nhan vat moi
event Minted:
    _to: indexed(address)
    _tokenId: indexed(uint256)
    _name: String[64]

interface ERC721Receiver:
    def onERC721Received(
            _operator: address,
            _from: address,
            _tokenId: uint256,
            _data: Bytes[1024]
        ) -> bytes4: nonpayable

# ---------------- Trang thai ----------------
name: public(String[32])
symbol: public(String[32])
minter: public(address)
baseURL: public(String[96])          # thu muc anh tren may chu web, VD http://host/nft-assets/
totalSupply: public(uint256)          # so nhan vat dang ton tai

# Thong tin rieng cua tung nhan vat (luu trong HashMap)
characterName: public(HashMap[uint256, String[64]])
characterDescription: public(HashMap[uint256, String[256]])

idToOwner: HashMap[uint256, address]
idToApprovals: HashMap[uint256, address]
ownerToNFTokenCount: HashMap[address, uint256]
ownerToOperators: HashMap[address, HashMap[address, bool]]

SUPPORTED_INTERFACES: constant(bytes4[3]) = [
    0x01ffc9a7,   # ERC-165
    0x80ac58cd,   # ERC-721
    0x5b5e139f,   # ERC-721 Metadata (name, symbol, tokenURI)
]

@deploy
def __init__(_baseURL: String[96]):
    self.minter = msg.sender
    self.baseURL = _baseURL
    self.name = "Digital Character Collection"
    self.symbol = "DCC"

@view
@external
def supportsInterface(interface_id: bytes4) -> bool:
    return interface_id in SUPPORTED_INTERFACES

# ---------------- Ham doc ----------------
@view
@external
def balanceOf(_owner: address) -> uint256:
    assert _owner != empty(address)
    return self.ownerToNFTokenCount[_owner]

@view
@external
def ownerOf(_tokenId: uint256) -> address:
    owner: address = self.idToOwner[_tokenId]
    assert owner != empty(address), "token khong ton tai"
    return owner

@view
@external
def getApproved(_tokenId: uint256) -> address:
    assert self.idToOwner[_tokenId] != empty(address), "token khong ton tai"
    return self.idToApprovals[_tokenId]

@view
@external
def isApprovedForAll(_owner: address, _operator: address) -> bool:
    return self.ownerToOperators[_owner][_operator]

@view
@external
def tokenURI(_tokenId: uint256) -> String[600]:
    # Tra ve JSON metadata: {"name": ..., "description": ..., "image": baseURL + id + ".png"}
    assert self.idToOwner[_tokenId] != empty(address), "token khong ton tai"
    return concat(
        '{"name": "', self.characterName[_tokenId],
        '", "description": "', self.characterDescription[_tokenId],
        '", "image": "', self.baseURL, uint2str(_tokenId), '.png"}'
    )

# ---------------- Ham noi bo ----------------
@view
@internal
def _isApprovedOrOwner(_spender: address, _tokenId: uint256) -> bool:
    owner: address = self.idToOwner[_tokenId]
    return owner == _spender or self.idToApprovals[_tokenId] == _spender or self.ownerToOperators[owner][_spender]

@internal
def _addTokenTo(_to: address, _tokenId: uint256):
    assert self.idToOwner[_tokenId] == empty(address), "token da ton tai"
    self.idToOwner[_tokenId] = _to
    self.ownerToNFTokenCount[_to] += 1

@internal
def _removeTokenFrom(_from: address, _tokenId: uint256):
    assert self.idToOwner[_tokenId] == _from
    self.idToOwner[_tokenId] = empty(address)
    self.ownerToNFTokenCount[_from] -= 1

@internal
def _clearApproval(_owner: address, _tokenId: uint256):
    assert self.idToOwner[_tokenId] == _owner
    if self.idToApprovals[_tokenId] != empty(address):
        self.idToApprovals[_tokenId] = empty(address)

@internal
def _transferFrom(_from: address, _to: address, _tokenId: uint256, _sender: address):
    assert self._isApprovedOrOwner(_sender, _tokenId), "khong co quyen chuyen"
    assert _to != empty(address), "khong chuyen den dia chi 0"
    self._clearApproval(_from, _tokenId)
    self._removeTokenFrom(_from, _tokenId)
    self._addTokenTo(_to, _tokenId)
    log Transfer(_from, _to, _tokenId)

# ---------------- Chuyen nhuong & uy quyen ----------------
@external
@payable
def transferFrom(_from: address, _to: address, _tokenId: uint256):
    self._transferFrom(_from, _to, _tokenId, msg.sender)

@external
@payable
def safeTransferFrom(_from: address, _to: address, _tokenId: uint256, _data: Bytes[1024] = b""):
    self._transferFrom(_from, _to, _tokenId, msg.sender)
    if _to.is_contract:
        returnValue: bytes4 = extcall ERC721Receiver(_to).onERC721Received(msg.sender, _from, _tokenId, _data)
        assert returnValue == method_id("onERC721Received(address,address,uint256,bytes)", output_type=bytes4)

@external
@payable
def approve(_approved: address, _tokenId: uint256):
    owner: address = self.idToOwner[_tokenId]
    assert owner != empty(address), "token khong ton tai"
    assert _approved != owner
    assert owner == msg.sender or self.ownerToOperators[owner][msg.sender], "khong co quyen approve"
    self.idToApprovals[_tokenId] = _approved
    log Approval(owner, _approved, _tokenId)

@external
def setApprovalForAll(_operator: address, _approved: bool):
    assert _operator != msg.sender
    self.ownerToOperators[msg.sender][_operator] = _approved
    log ApprovalForAll(msg.sender, _operator, _approved)

# ---------------- Mint / Burn ----------------
@external
def mint(_to: address, _tokenId: uint256, _name: String[64], _description: String[256]) -> bool:
    assert msg.sender == self.minter, "chi minter duoc tao nhan vat"
    assert _to != empty(address)
    assert len(_name) > 0, "ten nhan vat rong"
    self._addTokenTo(_to, _tokenId)                      # tao owner
    self.characterName[_tokenId] = _name                  # luu name
    self.characterDescription[_tokenId] = _description    # luu description
    self.totalSupply += 1
    log Transfer(empty(address), _to, _tokenId)           # chuan ERC-721: mint = chuyen tu 0x0
    log Minted(_to, _tokenId, _name)
    return True

@external
def burn(_tokenId: uint256):
    owner: address = self.idToOwner[_tokenId]
    assert owner != empty(address), "token khong ton tai"
    assert self._isApprovedOrOwner(msg.sender, _tokenId), "khong co quyen huy"
    self._clearApproval(owner, _tokenId)
    self._removeTokenFrom(owner, _tokenId)                    # dua token ve dia chi 0x0
    self.characterName[_tokenId] = empty(String[64])           # xoa name
    self.characterDescription[_tokenId] = empty(String[256])   # xoa description
    self.totalSupply -= 1
    log Transfer(owner, empty(address), _tokenId)

@external
def setBaseURL(_baseURL: String[96]):
    # cho phep cong ty doi may chu luu anh
    assert msg.sender == self.minter
    self.baseURL = _baseURL
