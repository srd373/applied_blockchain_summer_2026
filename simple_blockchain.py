# Python program to create Blockchain

import random

# For timestamp
import datetime

# Calculating the hash
# in order to add digital
# fingerprints to the blocks
import hashlib

# To store data
# in our blockchain
import json

from PIL.ImageChops import offset
# Flask is for creating the web
# app and jsonify is for
# displaying the blockchain
from flask import Flask, jsonify
from fontTools.unicodedata import block

# off-chain file hashes
offchain_file_hashes = {
'product-lot-A.json': 'e676e5689f329306dc3c519cae17f6ed37c0305e520be47d79983e94acce9a82',
'origin-certificate-A.json': '8bf7f4ba5b0ec202e247a1d09f2564e391b0ff34d57060849c27d95457d8efba',
'inspection-record-A.json': 'e743a07154f7490cf0270ce40ebe097ab92c1203e49a0b0d1b9a9516b1cba569',
'shipping-receipt-A.json': 'df437ce752bcbf5e8740822d62e133c024684ffc0e26ab777b25496ec26fb025',
'retail-receipt-A.json': '28492a6aeb7c1268b42def95c1e5ce4cc9a8da098b40e3932c27a55982d75aa8'
}

# owners list for supply chain
owners_list = ['', 'raw materials supplier', 'manufacturer', 'distributor', 'dispensers', 'patient']

class Accounts:
    def __init__(self, account_ID, balance, data):
        self.account_ID = account_ID
        self.balance = 100
        self.data = data

class Blockchain:

    # This function is created
    # to create the very first
    # block and set its hash to "0"
    def __init__(self):
        self.chain = []
        self.create_block(proof=1, previous_chain_hash='0', previous_owner=owners_list[0])

    # This function is created
    # to add further blocks
    # into the chain
    def create_block(self, proof, previous_chain_hash, previous_owner):
        block = {'index': len(self.chain) + 1,
                 'timestamp': str(datetime.datetime.now()),
                 'proof': proof,
                 'previous_chain_hash': previous_chain_hash,
                 'previous_off_chain_data_hash': random.choice(list(offchain_file_hashes.values())),
                 #'current_owner': owners_list[owners_list.index(previous_owner) + 1],
                 'previous_owner': owners_list[owners_list.index(previous_owner)+1]}
        self.chain.append(block)
        return block

    def create_bad_block(self, proof, previous_chain_hash, current_owner, attempting_owner):
        block = {'index': len(self.chain) + 1,
                 'timestamp': str(datetime.datetime.now()),
                 'proof': proof,
                 'previous_chain_hash': previous_chain_hash,
                 'previous_off_chain_data_hash': random.choice(list(offchain_file_hashes.values())),
                 'current_owner': current_owner,
                 'attempting_owner': attempting_owner}
        self.chain.append(block)
        return block

    # This function is created
    # to display the previous block
    def print_previous_block(self):
        return self.chain[-1]

    # This is the function for proof of work
    # and used to successfully mine the block
    def proof_of_work(self, previous_proof):
        new_proof = 1
        check_proof = False

        while check_proof is False:
            hash_operation = hashlib.sha256(
                str(new_proof**2 - previous_proof**2).encode()).hexdigest()
            if hash_operation[:5] == '00000':
                check_proof = True
            else:
                new_proof += 1

        return new_proof

    def hash(self, block):
        encoded_block = json.dumps(block, sort_keys=True).encode()
        return hashlib.sha256(encoded_block).hexdigest()

    def chain_valid(self, chain):
        previous_block = chain[0]
        block_index = 1

        while block_index < len(chain):
            block = chain[block_index]
            if block['previous_chain_hash'] != self.hash(previous_block):
                return False

            previous_proof = previous_block['proof']
            proof = block['proof']
            hash_operation = hashlib.sha256(
                str(proof**2 - previous_proof**2).encode()).hexdigest()

            if hash_operation[:5] != '00000':
                return False
            previous_block = block
            block_index += 1

        return True


# Creating the Web
# App using flask
app = Flask(__name__)

# Create the object of the class blockchain
blockchain = Blockchain()

# Create a separate chain for attempts to add bad blocks
bad_blockchain = Blockchain()

# Mining a new block
@app.route('/mine_block', methods=['GET'])
def mine_block():
    if(len(blockchain.chain) == len(owners_list)-1):
        return jsonify({'message': 'This blockchain is complete and no additional blocks may be added.'}), 200
    previous_block = blockchain.print_previous_block()
    previous_proof = previous_block['proof']
    proof = blockchain.proof_of_work(previous_proof)
    previous_chain_hash = blockchain.hash(previous_block)
    previous_owner = previous_block['previous_owner']
    block = blockchain.create_block(proof, previous_chain_hash, previous_owner)

    response = {'message': 'A block was added to the chain.',
                'index': block['index'],
                'timestamp': block['timestamp'],
                'proof': block['proof'],
                'previous_chain_hash': block['previous_chain_hash'],
                'previous_off_chain_data_hash': block['previous_off_chain_data_hash'],
                'previous_owner': block['previous_owner']}

    return jsonify(response), 200

# Unauthorized user (not current owner) attempts to mine a new block
@app.route('/unauthorized_mine_block', methods=['GET'])
def unauthorized_mine_block():
    if(len(blockchain.chain) == len(owners_list)-1):
        return jsonify({'message': 'This blockchain is complete and no additional blocks may be added.'}), 200
    previous_block = blockchain.print_previous_block()
    previous_proof = previous_block['proof']
    proof = blockchain.proof_of_work(previous_proof)
    previous_chain_hash = blockchain.hash(previous_block)
    previous_owner = previous_block['previous_owner']
    current_owner = owners_list[owners_list.index(previous_owner)+1]
    # set current owner to an unauthorized entity
    attempting_owner = owners_list[random.randint(1,4)]
    while(attempting_owner == owners_list[owners_list.index(previous_owner)+1]):
        attempting_owner = owners_list[random.randint(1,4)]
    bad_block = bad_blockchain.create_bad_block(proof, previous_chain_hash, current_owner, attempting_owner)

    response = {'message': 'Block was not added to the chain. Only the current owner is authorized to add a block to the chain.',
                'index': bad_block['index'],
                'timestamp': bad_block['timestamp'],
                'proof': bad_block['proof'],
                'previous_chain_hash': bad_block['previous_chain_hash'],
                'previous_off_chain_data_hash': bad_block['previous_off_chain_data_hash'],
                'current_owner': current_owner,
                'user_attempting_add_block': attempting_owner}

    return jsonify(response), 200

# attempt to add block with different hash value of chain
@app.route('/mine_bad_block', methods=['GET'])
def mine_bad_block():
    if(len(blockchain.chain) == len(owners_list)-1):
        return jsonify({'message': 'This blockchain is complete and no additional blocks may be added.'}), 200
    #previous_block = bad_blockchain.print_previous_block()
    previous_block = blockchain.print_previous_block()
    previous_proof = previous_block['proof']
    proof = bad_blockchain.proof_of_work(previous_proof)
    previous_chain_hash = bad_blockchain.hash(previous_block) + "g0t_H@cK3d" # can modify to test integrity check
    previous_owner = previous_block['previous_owner']
    current_owner = owners_list[owners_list.index(previous_owner)+1]
    bad_block = bad_blockchain.create_bad_block(proof, previous_chain_hash, previous_owner, current_owner)

    response = {'message': 'Block was not added to the chain as previous chain hash does not match.',
                'index': bad_block['index'],
                'timestamp': bad_block['timestamp'],
                'proof': bad_block['proof'],
                'previous_chain_hash': bad_block['previous_chain_hash'],
                'previous_off_chain_data_hash': bad_block['previous_off_chain_data_hash'],
                'current_owner': current_owner,
                'user_attempting_add_block': current_owner
                }

    return jsonify(response), 200

# Display blockchain in json format
@app.route('/get_chain', methods=['GET'])
def display_chain():
    response = {'chain': blockchain.chain,
                'length': len(blockchain.chain)}
    return jsonify(response), 200

# Display bad blockchain in json format (i.e., log of bad block addition attempts)
@app.route('/get_bad_chain', methods=['GET'])
def display_bad_chain():
    response = {'chain': bad_blockchain.chain,
                'length': len(bad_blockchain.chain)}
    return jsonify(response), 200

# Check validity of blockchain
@app.route('/valid', methods=['GET'])
def valid():
    valid = blockchain.chain_valid(blockchain.chain)

    if valid:
        response = {'message': 'The Blockchain is valid.'}
    else:
        response = {'message': 'The Blockchain is not valid.'}
    return jsonify(response), 200

# Run the flask server locally
app.run(host='127.0.0.1', port=5001)