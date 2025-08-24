from src.models.user import db
from datetime import datetime
import json

class Task(db.Model):
    __tablename__ = 'tasks'
    
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.String(10), nullable=False)  # YYYY-MM-DD
    time = db.Column(db.String(5), nullable=False)   # HH:MM
    description = db.Column(db.Text, nullable=False)
    intervals = db.Column(db.Text, nullable=False)   # JSON string
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __init__(self, date, time, description, intervals):
        self.date = date
        self.time = time
        self.description = description
        self.intervals = json.dumps(intervals) if isinstance(intervals, list) else intervals
    
    def to_dict(self):
        return {
            'id': self.id,
            'date': self.date,
            'time': self.time,
            'description': self.description,
            'intervals': json.loads(self.intervals) if self.intervals else [],
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    @staticmethod
    def from_dict(data):
        return Task(
            date=data.get('date'),
            time=data.get('time'),
            description=data.get('description'),
            intervals=data.get('intervals', [])
        )

class LayoutConfig(db.Model):
    __tablename__ = 'layout_configs'
    
    id = db.Column(db.Integer, primary_key=True)
    background_color = db.Column(db.String(7), default='#000000')
    brightness = db.Column(db.Integer, default=50)
    font_color = db.Column(db.String(7), default='#FFFFFF')
    font_type = db.Column(db.String(50), default='Arial')
    font_size = db.Column(db.Integer, default=16)
    background_image = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'backgroundColor': self.background_color,
            'brightness': self.brightness,
            'fontColor': self.font_color,
            'fontType': self.font_type,
            'fontSize': self.font_size,
            'backgroundImage': self.background_image,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    @staticmethod
    def from_dict(data):
        config = LayoutConfig()
        config.background_color = data.get('backgroundColor', '#000000')
        config.brightness = data.get('brightness', 50)
        config.font_color = data.get('fontColor', '#FFFFFF')
        config.font_type = data.get('fontType', 'Arial')
        config.font_size = data.get('fontSize', 16)
        config.background_image = data.get('backgroundImage')
        return config

class DisplayElement(db.Model):
    __tablename__ = 'display_elements'
    
    id = db.Column(db.Integer, primary_key=True)
    element_type = db.Column(db.String(50), nullable=False)
    x = db.Column(db.Integer, nullable=False)
    y = db.Column(db.Integer, nullable=False)
    label = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'type': self.element_type,
            'x': self.x,
            'y': self.y,
            'label': self.label,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    @staticmethod
    def from_dict(data):
        element = DisplayElement()
        element.element_type = data.get('type')
        element.x = data.get('x', 0)
        element.y = data.get('y', 0)
        element.label = data.get('label', '')
        return element

