import ape

SUPPLY = 1_000_000 * 10**18


def test_detail(erc20_contract, deployer):
    assert erc20_contract.name() == "Hello Token"
    assert erc20_contract.symbol() == "HTK"
    assert erc20_contract.decimals() == 18
    assert erc20_contract.totalSupply() == SUPPLY
    assert erc20_contract.balanceOf(deployer) == SUPPLY

def test_transfer(erc20_contract, deployer, accounts):
    receipt = erc20_contract.transfer(accounts[1], 500, sender=deployer)
    assert erc20_contract.balanceOf(accounts[1]) == 500
    assert erc20_contract.balanceOf(deployer) == SUPPLY - 500
    logs = list(receipt.decode_logs(erc20_contract.Transfer))
    assert logs[0].sender == deployer and logs[0].receiver == accounts[1] and logs[0].value == 500

def test_transfer_insufficient_fail(erc20_contract, accounts):
    with ape.reverts():
        erc20_contract.transfer(accounts[2], 1, sender=accounts[1])

def test_approve_transferFrom(erc20_contract, deployer, accounts):
    spender, receiver = accounts[1], accounts[2]
    erc20_contract.approve(spender, 1000, sender=deployer)
    assert erc20_contract.allowance(deployer, spender) == 1000
    erc20_contract.transferFrom(deployer, receiver, 300, sender=spender)
    assert erc20_contract.balanceOf(receiver) == 300
    assert erc20_contract.allowance(deployer, spender) == 700
    # vuot qua allowance con lai -> revert
    with ape.reverts():
        erc20_contract.transferFrom(deployer, receiver, 701, sender=spender)
