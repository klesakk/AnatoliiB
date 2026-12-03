import wallet
from mnemonic import Mnemonic
m = Mnemonic("english").generate(128)
print(m)
print(str(wallet.keypair_from(m).pubkey()))
