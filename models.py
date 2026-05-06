"""
Database Models - SQLAlchemy ORM
Defines the database structure for the application
"""

from app import db
from datetime import datetime


class Driver(db.Model):
    """
    Driver Model - Stores driver authentication information
    Table: driver
    """
    __tablename__ = 'driver'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    
    # Relationship with Trip
    trips = db.relationship('Trip', backref='driver', lazy=True)
    
    def __repr__(self):
        return f'<Driver {self.username}>'


class Trip(db.Model):
    """
    Trip Model - Stores emergency trip and traffic data
    Table: trip
    """
    __tablename__ = 'trip'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Driver who created this trip
    driver_id = db.Column(db.Integer, db.ForeignKey('driver.id'), nullable=False)
    
    # Location data
    current_location = db.Column(db.String(200), nullable=False)
    accident_location = db.Column(db.String(200), nullable=False)
    
    # Traffic and emergency data
    traffic_level = db.Column(db.String(20), nullable=False)  # Low, Medium, High
    emergency_level = db.Column(db.String(20), nullable=False)  # Critical, High, Medium, Low
    
    # Predicted route
    predicted_route = db.Column(db.Text)  # Stores route information
    
    # Timestamp
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f'<Trip {self.id} - Driver: {self.driver_id} - Emergency: {self.emergency_level}>'
