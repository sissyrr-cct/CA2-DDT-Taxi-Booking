import json
from pathlib import Path
from web3 import Web3

# Connect to the local Ganache
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))

if not w3.is_connected():
    raise SystemExit("Ganache is not connected")

print("Connected to Ganache!")

# Load my Solidity contract
with open("abi.json", "r") as file:
    abi = json.load(file)

address = input("Enter contract address: ")
address = Web3.to_checksum_address(address)

taxi = w3.eth.contract(address=address, abi=abi)

# Use the first two Ganache accounts
driver = w3.eth.accounts[0]
passenger = w3.eth.accounts[1]
fare = taxi.functions.FARE().call()

print("\nDriver:", driver)
print("Passenger:", passenger)
print("Fare:", w3.from_wei(fare, "ether"), "ETH")

# Start with a new contract
if taxi.functions.status().call() != 0:
    raise SystemExit("Please deploy a new contract")

# Test 1: Passenger books a taxi
print("\n1. Booking taxi")

tx = taxi.functions.bookTaxi().transact({
    "from": passenger,
    "value": fare,
    "gas": 300000
})

receipt = w3.eth.wait_for_transaction_receipt(tx)

if receipt.status != 1:
    raise SystemExit("Booking failed")

print("Booking successful")
print("Status:", taxi.functions.status().call())

# Test 2: Driver completes the journey
print("\n2. Completing journey")

tx = taxi.functions.completeJourney().transact({
    "from": driver,
    "gas": 300000
})

receipt = w3.eth.wait_for_transaction_receipt(tx)

if receipt.status != 1:
    raise SystemExit("Journey completion failed")

print("Journey completed")
print("Status:", taxi.functions.status().call())

# Test 3: Passenger confirms payment
print("\n3. Releasing payment")

tx = taxi.functions.confirmAndPay().transact({
    "from": passenger,
    "gas": 300000
})

receipt = w3.eth.wait_for_transaction_receipt(tx)

if receipt.status != 1:
    raise SystemExit("Payment failed")

print("Payment released to driver")
print("Status:", taxi.functions.status().call())

# Show final results
print("\nFinal booking details:")

details = taxi.functions.getBookingDetails().call()

print("Passenger:", details[0])
print("Driver:", details[1])
print("Fare:", details[2], "wei")
print("Booking status:", details[3])
print("Contract balance:", w3.eth.get_balance(address), "wei")