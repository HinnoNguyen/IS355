import pytest

@pytest.fixture
def deployer(accounts):
    return accounts[0]

@pytest.fixture
def contract(deployer, project):
    return deployer.deploy(project.VerySimpleToken)


# ---- Cac fixture bo sung cho phan A (TokenWithInflation), B (ERC-20), C (CrowdSale) ----
@pytest.fixture
def inflation_contract(deployer, project):
    return deployer.deploy(project.TokenWithInflation)

@pytest.fixture
def erc20_contract(deployer, project):
    # name, symbol, decimals, supply  ->  totalSupply = 1_000_000 * 10**18
    return deployer.deploy(project.ERC20Token, "Hello Token", "HTK", 18, 1_000_000)

@pytest.fixture
def crowdsale(deployer, project):
    # 10_000 token, gia 0.01 ETH / token -> toi da ban duoc ~5000 token (50 ETH)
    return deployer.deploy(project.CrowdSaleToken_23520588, "Crowd Sale Token", "CST", 18, 10_000)
