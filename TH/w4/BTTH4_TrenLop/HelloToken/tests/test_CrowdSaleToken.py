import ape

DAY = 24 * 3600
ETH = 10**18


def test_init(crowdsale, deployer):
    assert crowdsale.beneficiary() == deployer
    assert crowdsale.minFundingGoal() == 30 * ETH
    assert crowdsale.maxFundingGoal() == 50 * ETH
    assert crowdsale.price() == ETH // 100          # 0.01 ETH / token
    assert crowdsale.totalSupply() == 10_000 * ETH  # 10_000 token, 18 decimals
    assert crowdsale.balanceOf(deployer) == crowdsale.totalSupply()
    assert not crowdsale.crowdsaleClosed()

def test_buy_token(crowdsale, deployer, accounts):
    buyer = accounts[1]
    receipt = buyer.transfer(crowdsale, "1 ether")        # goi __default__
    assert crowdsale.balanceOf(buyer) == 100 * ETH        # 1 ETH = 100 token
    assert crowdsale.balanceOf(deployer) == 9_900 * ETH
    assert crowdsale.ethBalances(buyer) == ETH
    assert crowdsale.amountRaised() == ETH
    assert crowdsale.balance == ETH
    payment = list(receipt.decode_logs(crowdsale.Payment))[0]
    assert payment.buyer == buyer and payment.value == ETH

def test_buy_rules_fail(crowdsale, deployer, accounts):
    with ape.reverts():                       # beneficiary khong duoc tu mua
        deployer.transfer(crowdsale, "1 ether")
    with ape.reverts():                       # it hon 0.01 ETH
        accounts[1].transfer(crowdsale, "0.001 ether")
    with ape.reverts():                       # vuot muc toi da 50 ETH
        accounts[1].transfer(crowdsale, "50 ether")

def test_check_goal_before_deadline_fail(crowdsale, deployer):
    with ape.reverts():
        crowdsale.checkGoalReached(sender=deployer)

def test_goal_reached_beneficiary_withdraw(crowdsale, deployer, accounts, chain):
    accounts[1].transfer(crowdsale, "20 ether")
    accounts[2].transfer(crowdsale, "15 ether")      # tong 35 ETH >= 30 ETH
    chain.pending_timestamp += 101 * DAY             # qua han 100 ngay
    crowdsale.checkGoalReached(sender=deployer)
    assert crowdsale.fundingGoalReached() and crowdsale.crowdsaleClosed()
    with ape.reverts():                              # da dong, khong mua them duoc
        accounts[3].transfer(crowdsale, "1 ether")
    before = deployer.balance
    receipt = crowdsale.safeWithdrawal(sender=deployer)
    assert crowdsale.balance == 0
    assert deployer.balance == before + 35 * ETH - receipt.total_fees_paid

def test_goal_not_reached_refund(crowdsale, deployer, accounts, chain):
    buyer = accounts[1]
    buyer.transfer(crowdsale, "10 ether")            # chi 10 ETH < 30 ETH
    chain.pending_timestamp += 101 * DAY
    crowdsale.checkGoalReached(sender=deployer)
    assert not crowdsale.fundingGoalReached() and crowdsale.crowdsaleClosed()
    before = buyer.balance
    receipt = crowdsale.safeWithdrawal(sender=buyer)
    assert buyer.balance == before + 10 * ETH - receipt.total_fees_paid
    assert crowdsale.balanceOf(buyer) == 0
    assert crowdsale.ethBalances(buyer) == 0
    assert crowdsale.balanceOf(deployer) == crowdsale.totalSupply()
