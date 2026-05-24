
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_pymongo import PyMongo
from bson.objectid import ObjectId
from dotenv import load_dotenv
import os


# Load .env file
load_dotenv()

app = Flask(__name__)
app.secret_key = "ukwenza-secret-key"

app.config["MONGO_URI"] = os.getenv(
    "MONGO_URI",
    "mongodb://localhost:27017/ukwenza"
)

mongo = PyMongo(app)

@app.route('/')
def home():
    services = list(mongo.db.services.find().limit(8))
    providers = list(mongo.db.providers.find().limit(6))
    return render_template('index.html', services=services, providers=providers)

@app.route('/marketplace')
def marketplace():
    category = request.args.get('category')
    query = {}

    if category:
        query["category"] = category

    services = list(mongo.db.services.find(query))
    return render_template('marketplace.html', services=services)

@app.route('/provider/<provider_id>')
def provider_profile(provider_id):
    provider = mongo.db.providers.find_one({"_id": ObjectId(provider_id)})
    return render_template('provider.html', provider=provider)

@app.route('/become-provider', methods=['GET', 'POST'])
def become_provider():
    if request.method == 'POST':
        provider_data = {
            "name": request.form.get('name'),
            "profession": request.form.get('profession'),
            "location": request.form.get('location'),
            "bio": request.form.get('bio'),
            "rate": request.form.get('rate'),
            "image": request.form.get('image'),
        }

        mongo.db.providers.insert_one(provider_data)

        service_data = {
            "title": request.form.get('service_title'),
            "category": request.form.get('profession'),
            "price": request.form.get('rate'),
            "location": request.form.get('location'),
            "provider_name": request.form.get('name'),
            "description": request.form.get('bio')
        }

        mongo.db.services.insert_one(service_data)

        flash("Profile successfully created!", "success")
        return redirect(url_for('marketplace'))

    return render_template('become_provider.html')

@app.route('/seed')
def seed():
    mongo.db.providers.delete_many({})
    mongo.db.services.delete_many({})

    sample_providers = [
        {
            "name": "Internet Athi",
            "profession": "Artist & Creative Consultant",
            "location": "Cape Town",
            "bio": "Independent creative offering performance, strategy and consultation.",
            "rate": "R2500",
            "image": "https://images.unsplash.com/photo-1500648767791-00dcc994a43e"
        },
        {
            "name": "Nomvula Records",
            "profession": "Producer",
            "location": "Johannesburg",
            "bio": "Production, mixing and mastering services.",
            "rate": "R1800",
            "image": "https://images.unsplash.com/photo-1493225457124-a3eb161ffa5f"
        }
    ]

    mongo.db.providers.insert_many(sample_providers)

    sample_services = [
        {
            "title": "Music Production",
            "category": "Producer",
            "price": "R1800",
            "location": "Johannesburg",
            "provider_name": "Nomvula Records",
            "description": "Professional music production."
        },
        {
            "title": "Artist Consultation",
            "category": "Consultant",
            "price": "R1200",
            "location": "Cape Town",
            "provider_name": "Internet Athi",
            "description": "Creative strategy and rollout planning."
        }
    ]

    mongo.db.services.insert_many(sample_services)

    return "Database seeded successfully!"

if __name__ == "__main__":
    app.run(debug=True)
