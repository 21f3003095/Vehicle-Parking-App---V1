from flask_restful import Resource, Api
from app import app
from models import db, Parking_lot

api= Api(app)

class parking_lotResource(Resource):
    def get(self):
        parking_lots = Parking_lot.query.all()
        return {'parking_lots': [{
            'id': parking_lot.id,
            'name': parking_lot.name
        } for parking_lot in parking_lots]
        }

api.add_resource(parking_lotResource, '/api/parking_lot')