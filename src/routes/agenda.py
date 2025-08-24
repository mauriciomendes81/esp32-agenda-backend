from flask import Blueprint, request, jsonify
from src.models.user import db
from src.models.task import Task, LayoutConfig, DisplayElement
from datetime import datetime, timedelta
import json

agenda_bp = Blueprint('agenda', __name__)

# Rotas para Tarefas
@agenda_bp.route('/tasks', methods=['GET'])
def get_tasks():
    """Obter todas as tarefas"""
    try:
        tasks = Task.query.order_by(Task.date.asc(), Task.time.asc()).all()
        return jsonify({
            'success': True,
            'tasks': [task.to_dict() for task in tasks]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@agenda_bp.route('/tasks', methods=['POST'])
def create_task():
    """Criar nova tarefa"""
    try:
        data = request.get_json()
        
        if not data or not all(k in data for k in ['date', 'time', 'description']):
            return jsonify({
                'success': False,
                'error': 'Dados obrigatórios: date, time, description'
            }), 400
        
        task = Task.from_dict(data)
        db.session.add(task)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'task': task.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@agenda_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Deletar tarefa"""
    try:
        task = Task.query.get_or_404(task_id)
        db.session.delete(task)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Tarefa deletada com sucesso'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@agenda_bp.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    """Atualizar tarefa"""
    try:
        task = Task.query.get_or_404(task_id)
        data = request.get_json()
        
        if 'date' in data:
            task.date = data['date']
        if 'time' in data:
            task.time = data['time']
        if 'description' in data:
            task.description = data['description']
        if 'intervals' in data:
            task.intervals = json.dumps(data['intervals'])
        
        task.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'task': task.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Rotas para Configuração de Layout
@agenda_bp.route('/layout', methods=['GET'])
def get_layout():
    """Obter configuração de layout atual"""
    try:
        layout = LayoutConfig.query.first()
        if not layout:
            # Criar configuração padrão
            layout = LayoutConfig()
            db.session.add(layout)
            db.session.commit()
        
        return jsonify({
            'success': True,
            'layout': layout.to_dict()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@agenda_bp.route('/layout', methods=['POST'])
def update_layout():
    """Atualizar configuração de layout"""
    try:
        data = request.get_json()
        layout = LayoutConfig.query.first()
        
        if not layout:
            layout = LayoutConfig.from_dict(data)
            db.session.add(layout)
        else:
            layout.background_color = data.get('backgroundColor', layout.background_color)
            layout.brightness = data.get('brightness', layout.brightness)
            layout.font_color = data.get('fontColor', layout.font_color)
            layout.font_type = data.get('fontType', layout.font_type)
            layout.font_size = data.get('fontSize', layout.font_size)
            layout.background_image = data.get('backgroundImage', layout.background_image)
            layout.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'layout': layout.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Rotas para Elementos do Display
@agenda_bp.route('/display-elements', methods=['GET'])
def get_display_elements():
    """Obter todos os elementos do display"""
    try:
        elements = DisplayElement.query.all()
        return jsonify({
            'success': True,
            'elements': [element.to_dict() for element in elements]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@agenda_bp.route('/display-elements', methods=['POST'])
def create_display_element():
    """Criar novo elemento do display"""
    try:
        data = request.get_json()
        
        if not data or not all(k in data for k in ['type', 'x', 'y', 'label']):
            return jsonify({
                'success': False,
                'error': 'Dados obrigatórios: type, x, y, label'
            }), 400
        
        element = DisplayElement.from_dict(data)
        db.session.add(element)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'element': element.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@agenda_bp.route('/display-elements/<int:element_id>', methods=['DELETE'])
def delete_display_element(element_id):
    """Deletar elemento do display"""
    try:
        element = DisplayElement.query.get_or_404(element_id)
        db.session.delete(element)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Elemento deletado com sucesso'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Rota para ESP32
@agenda_bp.route('/esp32/config', methods=['GET'])
def get_esp32_config():
    """Obter configuração completa para o ESP32"""
    try:
        # Obter tarefas
        tasks = Task.query.order_by(Task.date.asc(), Task.time.asc()).all()
        
        # Obter layout
        layout = LayoutConfig.query.first()
        if not layout:
            layout = LayoutConfig()
        
        # Obter elementos do display
        elements = DisplayElement.query.all()
        
        # Obter próxima tarefa
        now = datetime.now()
        today = now.strftime('%Y-%m-%d')
        current_time = now.strftime('%H:%M')
        
        next_task = None
        for task in tasks:
            task_datetime = datetime.strptime(f"{task.date} {task.time}", '%Y-%m-%d %H:%M')
            if task_datetime > now:
                next_task = task.to_dict()
                break
        
        config = {
            'tasks': [task.to_dict() for task in tasks],
            'layout': layout.to_dict(),
            'elements': [element.to_dict() for element in elements],
            'nextTask': next_task,
            'currentDateTime': now.isoformat(),
            'timestamp': now.isoformat()
        }
        
        return jsonify({
            'success': True,
            'config': config
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@agenda_bp.route('/esp32/status', methods=['GET'])
def esp32_status():
    """Status do sistema para ESP32"""
    try:
        now = datetime.now()
        tasks_count = Task.query.count()
        
        return jsonify({
            'success': True,
            'status': 'online',
            'timestamp': now.isoformat(),
            'tasksCount': tasks_count,
            'message': 'Sistema funcionando normalmente'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Rota para verificar alertas
@agenda_bp.route('/alerts', methods=['GET'])
def get_alerts():
    """Verificar alertas ativos"""
    try:
        now = datetime.now()
        alerts = []
        
        tasks = Task.query.all()
        for task in tasks:
            task_datetime = datetime.strptime(f"{task.date} {task.time}", '%Y-%m-%d %H:%M')
            
            if task_datetime > now:
                intervals = json.loads(task.intervals) if task.intervals else []
                
                for interval in intervals:
                    alert_time = task_datetime - timedelta(
                        hours=interval.get('hours', 0),
                        minutes=interval.get('minutes', 0)
                    )
                    
                    # Verificar se o alerta deve ser ativado (dentro de 1 minuto)
                    time_diff = abs((alert_time - now).total_seconds())
                    if time_diff <= 60:  # 1 minuto de tolerância
                        alerts.append({
                            'taskId': task.id,
                            'description': task.description,
                            'taskTime': task_datetime.isoformat(),
                            'alertTime': alert_time.isoformat(),
                            'interval': interval
                        })
        
        return jsonify({
            'success': True,
            'alerts': alerts,
            'hasAlerts': len(alerts) > 0
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

