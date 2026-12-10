#!/usr/bin/env python3
import services.ton_trading as TT
print("venue", TT._venue("EQAAFqOcEcj9auQLAb5WvbZUUl_f2TMzEMgzCm2J1OSW5kE9"))
print("venue bogus", TT._venue("EQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAM9c"))
