from flask import Flask, request, jsonify
from models import db, Donation

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# Initialize database
with app.app_context():
    db.create_all()

# Home route
@app.route('/')
def home():
    return "Welcome to the Food Donation API!"

# Create a new donation (Donor posts)
@app.route('/donate', methods=['POST'])
def donate_food():
    data = request.get_json()
    donation = Donation(
        donor_name=data['donor_name'],
        food_description=data['food_description'],
        quantity=data['quantity']
    )
    db.session.add(donation)
    db.session.commit()
    return jsonify({'message': 'Donation created successfully'}), 201

# View all available donations
@app.route('/donations', methods=['GET'])
def get_donations():
    donations = Donation.query.filter_by(status='available').all()
    result = [
        {
            'id': d.id,
            'donor_name': d.donor_name,
            'food_description': d.food_description,
            'quantity': d.quantity,
            'status': d.status
        } for d in donations
    ]
    return jsonify(result)

# Claim a donation (Recipient)
@app.route('/claim/<int:donation_id>', methods=['POST'])
def claim_donation(donation_id):
    data = request.get_json()
    donation = Donation.query.get_or_404(donation_id)

    if donation.status != 'available':
        return jsonify({'message': 'Donation already claimed or picked up'}), 400

    donation.status = 'claimed'
    donation.recipient_name = data['recipient_name']
    db.session.commit()
    return jsonify({'message': 'Donation claimed successfully'})

# Mark donation as picked up
@app.route('/pickup/<int:donation_id>', methods=['POST'])
def pickup_donation(donation_id):
    donation = Donation.query.get_or_404(donation_id)

    if donation.status != 'claimed':
        return jsonify({'message': 'Donation not claimed yet'}), 400

    donation.status = 'picked_up'
    db.session.commit()
    return jsonify({'message': 'Donation marked as picked up'})

if __name__ == '__main__':
    app.run(debug=True)
