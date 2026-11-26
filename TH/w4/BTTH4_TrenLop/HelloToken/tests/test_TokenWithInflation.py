import ape


def test_owner(inflation_contract, deployer):
    assert inflation_contract.owner() == deployer
    assert inflation_contract.balances(deployer) == 10000

def test_mint_by_owner(inflation_contract, deployer):
    inflation_contract.mint(50000, sender=deployer)
    # mint GAN (khong cong them) so du cua owner bang _new_supply
    assert inflation_contract.balances(deployer) == 50000

def test_mint_not_owner_fail(inflation_contract, accounts):
    with ape.reverts():
        inflation_contract.mint(99999, sender=accounts[1])
    assert inflation_contract.balances(accounts[1]) == 0
