# @version ^0.4.3
# Contract gia lap mot ung dung nhan NFT (chi dung de test safeTransferFrom)

accept: public(bool)
lastTokenId: public(uint256)
lastData: public(Bytes[1024])

@deploy
def __init__(_accept: bool):
    self.accept = _accept

@external
def onERC721Received(_operator: address, _from: address, _tokenId: uint256, _data: Bytes[1024]) -> bytes4:
    self.lastTokenId = _tokenId
    self.lastData = _data
    if self.accept:
        return method_id("onERC721Received(address,address,uint256,bytes)", output_type=bytes4)
    return 0x00000000
