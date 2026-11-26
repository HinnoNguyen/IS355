"""Demo ban token (ICO) tren mang test cuc bo cua Ape: ape run crowdsale_demo"""
from ape import accounts, chain, project
from ape.exceptions import ContractLogicError

ETH = 10**18
DAY = 24 * 3600


def show(c, who):
    for name, acc in who:
        print(f"   {name:<12} token = {c.balanceOf(acc) / ETH:>10,.2f} CST | ETH da gop = {c.ethBalances(acc) / ETH:>5.2f}")
    print(f"   amountRaised = {c.amountRaised() / ETH} ETH | contract balance = {c.balance / ETH} ETH")


def main():
    owner, alice, bob = accounts.test_accounts[0:3]
    who = [("beneficiary", owner), ("alice", alice), ("bob", bob)]

    c = owner.deploy(project.CrowdSaleToken_23520588, "Crowd Sale Token", "CST", 18, 10_000)
    print(f"[1] Deploy CrowdSaleToken_23520588 tai {c.address}")
    print(f"   {c.name()} ({c.symbol()}), totalSupply = {c.totalSupply() / ETH:,.0f} token")
    print(f"   price = {c.price() / ETH} ETH/token, min = {c.minFundingGoal() / ETH} ETH, max = {c.maxFundingGoal() / ETH} ETH")

    print("\n[2] alice mua 20 ETH, bob mua 15 ETH (gui ETH vao contract -> __default__)")
    for name, acc, amount in (("alice", alice, 20), ("bob", bob, 15)):
        r = acc.transfer(c, f"{amount} ether")
        p = list(r.decode_logs(c.Payment))[0]
        print(f"   tx {r.txn_hash[:18]}... block {r.block_number}: Payment(buyer={name}, value={p.value / ETH} ETH)")
    show(c, who)

    print("\n[3] Goi checkGoalReached() truoc han -> bi tu choi")
    try:
        c.checkGoalReached.call(sender=owner)   # eth_call: thu truoc, khong tao giao dich
    except ContractLogicError as e:
        print("   revert:", type(e).__name__, "- block.timestamp <= deadline")

    chain.pending_timestamp += 101 * DAY
    print("\n[4] Tua thoi gian qua 101 ngay, goi checkGoalReached()")
    c.checkGoalReached(sender=owner)
    print(f"   fundingGoalReached = {c.fundingGoalReached()}, crowdsaleClosed = {c.crowdsaleClosed()}")

    print("\n[5] beneficiary goi safeWithdrawal() rut ETH")
    before = owner.balance
    r = c.safeWithdrawal(sender=owner)
    print(f"   beneficiary nhan them {(owner.balance - before + r.total_fees_paid) / ETH} ETH")
    show(c, who)
