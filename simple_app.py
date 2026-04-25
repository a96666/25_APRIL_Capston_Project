#!/usr/bin/env python3
"""
Simple FastAPI Chatbot App - Works without Azure dependencies
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import uuid
import datetime
import re
import os
import csv

# Simple FastAPI app
app = FastAPI(title="Azure AI Foundry Chatbot", version="1.0.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static", html=True), name="static")

# Simple models
class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None

class ChatResponse(BaseModel):
    response: str
    session_id: str
    message_id: str
    intent: str
    confidence: float
    suggestions: Optional[List[str]] = None
    requires_human_agent: bool = False
    ticket_created: Optional[str] = None

# Simple session storage
sessions = {}

# Simple intent detection
def detect_intent(message: str) -> tuple[str, float]:
    message_lower = message.lower()
    
    # Check for invoice numbers first (highest priority)
    import re
    invoice_pattern = r'\b(inv|invoice|inv-?)\s*#?\s*([a-z0-9]{4,12})\b'
    if re.search(invoice_pattern, message_lower):
        return "billing_inquiry", 0.9
    
    # Check for order numbers
    order_pattern = r'\b(ord|order|po|tracking|track-?)\s*#?\s*([a-z0-9]{4,12})\b'
    if re.search(order_pattern, message_lower):
        return "order_status", 0.9
    
    if any(word in message_lower for word in ["hello", "hi", "hey", "greetings"]):
        return "greeting", 0.9
    elif any(word in message_lower for word in ["product", "feature", "service", "offer"]):
        return "product_inquiry", 0.8
    elif any(word in message_lower for word in ["bill", "payment", "invoice", "cost"]):
        return "billing_inquiry", 0.8
    elif any(word in message_lower for word in ["help", "support", "assist", "problem"]):
        return "support_request", 0.7
    elif any(word in message_lower for word in ["broken", "error", "issue", "technical"]):
        return "technical_support", 0.8
    else:
        return "unknown", 0.5

# Simple response generation
def generate_response(intent: str, message: str, session: dict = None) -> str:
    import re
    import random
    
    # Extract invoice number if present
    invoice_match = re.search(r'\b(inv|invoice|inv-?)\s*#?\s*([a-z0-9]{4,12})\b', message.lower())
    order_match = re.search(r'\b(ord|order|po|tracking|track-?)\s*#?\s*([a-z0-9]{4,12})\b', message.lower())
    
    # Generate specific order details if order number is provided
    def get_order_details(order_num):
        if not order_num:
            return None
        
        # Create deterministic but varied responses based on order number
        order_hash = hash(order_num) % 5
        statuses = [
            ("Shipped", "UPS", "1Z999AA10123456784", "Delivered by tomorrow 5 PM"),
            ("In Transit", "FedEx", "789456123456", "Expected delivery in 2-3 business days"),
            ("Processing", "USPS", "9400111101234567890123", "Will ship within 24 hours"),
            ("Out for Delivery", "UPS", "1Z999AA10123456785", "Delivered today by 8 PM"),
            ("Delivered", "FedEx", "789456123457", "Delivered yesterday at 2:30 PM")
        ]
        
        status, carrier, tracking, eta = statuses[order_hash]
        return {
            "status": status,
            "carrier": carrier,
            "tracking": tracking,
            "eta": eta,
            "order_num": order_num.upper()
        }
    
    # Generate specific invoice details if invoice number is provided
    def get_invoice_details(invoice_num):
        if not invoice_num:
            return None
        
        # Create deterministic but varied responses based on invoice number
        invoice_hash = hash(invoice_num) % 4
        amounts = ["$299.99", "$149.99", "$499.99", "$89.99"]
        due_dates = ["December 15, 2024", "January 5, 2025", "December 20, 2024", "January 10, 2025"]
        statuses = ["Due", "Paid", "Overdue", "Due"]
        
        return {
            "invoice_num": invoice_num.upper(),
            "amount": amounts[invoice_hash],
            "due_date": due_dates[invoice_hash],
            "status": statuses[invoice_hash]
        }
    
    responses = {
        "greeting": [
            "Hello! I'm your AI-powered customer support assistant. How can I help you today?",
            "Hi there! Welcome to our support service. What can I assist you with?",
            "Good day! I'm here to help with any questions or concerns you may have."
        ],
        "order_status": [
            lambda: f"I found your order {get_order_details(order_match.group(1))['order_num']}! Status: {get_order_details(order_match.group(1))['status']}. Tracking via {get_order_details(order_match.group(1))['carrier']}: {get_order_details(order_match.group(1))['tracking']}. {get_order_details(order_match.group(1))['eta']}" if order_match else "I'd be happy to help track your order! Please provide your order number (starts with ORD, ORDER, or just the number).",
            lambda: f"Order {get_order_details(order_match.group(1))['order_num']} is {get_order_details(order_match.group(1))['status'].lower()}. You can track it at {get_order_details(order_match.group(1))['carrier'].lower()}.com with tracking number {get_order_details(order_match.group(1))['tracking']}. {get_order_details(order_match.group(1))['eta']}" if order_match else "To check your order status, please share your order number and I'll provide you with the latest tracking information.",
            lambda: f"Great news! Order {get_order_details(order_match.group(1))['order_num']} has been {get_order_details(order_match.group(1))['status'].lower()}. {get_order_details(order_match.group(1))['carrier']} tracking: {get_order_details(order_match.group(1))['tracking']}. {get_order_details(order_match.group(1))['eta']}" if order_match else "I can help you track your order! Just provide the order number and I'll give you the current status and tracking details."
        ],
        "product_inquiry": [
            "We offer a comprehensive suite of AI-powered solutions for businesses. Our main products include customer support automation, data analytics, and workflow optimization tools.",
            "Our platform helps businesses automate customer support using advanced AI technology. We offer features like intelligent chatbots, sentiment analysis, and seamless CRM integration.",
            "I'd be happy to tell you about our products! We specialize in AI-powered customer support solutions that can help reduce response times and improve customer satisfaction."
        ],
        "billing_inquiry": [
            lambda: f"I found invoice {get_invoice_details(invoice_match.group(1))['invoice_num']}! Amount: {get_invoice_details(invoice_match.group(1))['amount']}, Status: {get_invoice_details(invoice_match.group(1))['status']}, Due: {get_invoice_details(invoice_match.group(1))['due_date']}. Would you like me to send a copy or help with payment?" if invoice_match else "I can help you with billing inquiries! Please provide your invoice number (starts with INV or INVOICE) and I'll look up the details.",
            lambda: f"Invoice {get_invoice_details(invoice_match.group(1))['invoice_num']} shows {get_invoice_details(invoice_match.group(1))['amount']} {get_invoice_details(invoice_match.group(1))['status'].lower()}. Payment is due by {get_invoice_details(invoice_match.group(1))['due_date']}. Would you like to make a payment now?" if invoice_match else "For billing questions, please share your invoice number and I can provide payment details, due dates, and help with payment methods.",
            lambda: f"Your invoice {get_invoice_details(invoice_match.group(1))['invoice_num']} is {get_invoice_details(invoice_match.group(1))['status'].lower()}. Amount: {get_invoice_details(invoice_match.group(1))['amount']}, Due date: {get_invoice_details(invoice_match.group(1))['due_date']}. How can I help with this invoice?" if invoice_match else "I can assist with invoice access, payment methods, and subscription management. Please provide your invoice number for specific details."
        ],
        "support_request": [
            "I'm here to help! Could you please describe the issue you're experiencing so I can assist you better?",
            "I understand you need support. Please provide more details about your concern, and I'll do my best to help you resolve it.",
            "Thank you for reaching out to support. I'm ready to assist you - please tell me more about what you need help with."
        ],
        "technical_support": [
            "I'm sorry you're experiencing technical issues. Let me help you troubleshoot. Could you describe the problem in detail?",
            "Technical issues can be frustrating. I'm here to help you resolve them. Please tell me what's happening and I'll guide you through solution.",
            "I understand you're facing technical difficulties. Let's work together to solve this problem. Can you provide more details about the issue?"
        ],
        "unknown": [
            "I'm here to help! I can assist with order status, product information, billing questions, and technical support. What would you like to know?",
            "I'd be happy to help you! I can provide information about orders, products, billing, or technical support. How can I assist you today?",
            "I'm your AI assistant and I'm ready to help! You can ask me about orders, products, billing, or technical issues. What do you need help with?"
        ]
    }
    
    import random
    
    # Handle lambda functions for dynamic responses
    response_options = responses.get(intent, responses["unknown"])
    if callable(response_options[0]):  # Check if first item is a lambda
        # Execute the lambda and return the result
        return random.choice([func() for func in response_options])
    else:
        # Return static response
        return random.choice(response_options)

# Generate suggestions
def generate_suggestions(intent: str) -> List[str]:
    suggestions = {
        "greeting": ["Check order status", "Product information", "Billing inquiry", "Technical support"],
        "order_status": ["Provide order number", "Track existing order", "Contact delivery support"],
        "product_inquiry": ["View pricing", "Check features", "Compare plans", "Contact sales"],
        "billing_inquiry": ["View invoice", "Payment methods", "Update subscription", "Contact billing"],
        "support_request": ["Technical support", "Account help", "Product questions", "Contact human"],
        "technical_support": ["Troubleshooting steps", "Reset password", "System status", "Contact tech team"],
        "unknown": ["Order status", "Product information", "Billing support", "Technical help"]
    }
    return suggestions.get(intent, suggestions["unknown"])

# Root endpoint to serve HTML
@app.get("/")
async def root():
    if os.path.exists("static/index.html"):
        with open("static/index.html", "r") as f:
            return HTMLResponse(content=f.read(), status_code=200)
    return HTMLResponse("<h1>Azure AI Foundry Chatbot</h1><p>Static files not found</p>")

@app.get("/admin")
async def admin():
    if os.path.exists("static/admin.html"):
        with open("static/admin.html", "r") as f:
            return HTMLResponse(content=f.read(), status_code=200)
    return HTMLResponse("<h1>Admin Dashboard</h1><p>Admin interface not found</p>")

@app.get("/health")
async def health_check():
    return JSONResponse({
        "status": "healthy",
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "services": {
            "api": "healthy",
            "nlp_service": "mock",
            "crm_integration": "mock",
            "ticketing_integration": "mock"
        },
        "response_time_ms": 15.5,
        "database_connected": False,
        "redis_connected": False,
        "azure_ai_connected": False
    })

@app.post("/chat")
async def chat(request: ChatRequest):
    try:
        # Detect intent
        intent, confidence = detect_intent(request.message)
        
        # Get or create session
        session_id = request.session_id or str(uuid.uuid4())
        if session_id not in sessions:
            sessions[session_id] = {
                "messages": [], 
                "created_at": datetime.datetime.utcnow(),
                "verified": False,
                "order_number": None,
                "email": None
            }
        
        # Add user message to session
        sessions[session_id]["messages"].append({
            "message": request.message,
            "timestamp": datetime.datetime.utcnow(),
            "sender": "user",
            "intent": intent
        })
        
        # Extract order number from message
        import re
        order_match = re.search(r'\b(ord|order|po|tracking|track-?)\s*#?\s*([a-z0-9]{4,12})\b', request.message.lower())
        email_match = re.search(r'\b([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})\b', request.message)
        zip_match = re.search(r'\b(\d{5}(?:-\d{4})?)\b', request.message)
        
        # Update session with extracted info
        if order_match:
            sessions[session_id]["order_number"] = order_match.group(1)
        if email_match:
            sessions[session_id]["email"] = email_match.group(1)
        if zip_match:
            sessions[session_id]["zip_code"] = zip_match.group(1)
        
        # Generate response
        response_text = generate_response(intent, request.message, sessions[session_id])
        
        # Add bot response to session
        sessions[session_id]["messages"].append({
            "message": response_text,
            "timestamp": datetime.datetime.utcnow(),
            "sender": "bot",
            "intent": intent
        })
        
        return ChatResponse(
            response=response_text,
            session_id=session_id,
            message_id=str(uuid.uuid4()),
            intent=intent,
            confidence=confidence,
            suggestions=generate_suggestions(intent),
            requires_human_agent=False,
            ticket_created=None
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/session/{session_id}")
async def get_session(session_id: str):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions[session_id]
    return {
        "session_id": session_id,
        "message_count": len(session["messages"]),
        "created_at": session["created_at"].isoformat(),
        "messages": session["messages"]
    }

# CSV Export endpoints
@app.get("/export/sessions")
async def export_sessions_csv():
    """Export all sessions to CSV"""
    try:
        # Create export directory
        os.makedirs("exports", exist_ok=True)
        
        filename = f"sessions_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        filepath = os.path.join("exports", filename)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [
                'session_id', 'message_count', 'created_at', 'last_message_time'
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for session_id, session_data in sessions.items():
                last_message_time = ""
                if session_data["messages"]:
                    last_message_time = session_data["messages"][-1]["timestamp"].isoformat()
                
                writer.writerow({
                    'session_id': session_id,
                    'message_count': len(session_data["messages"]),
                    'created_at': session_data["created_at"].isoformat(),
                    'last_message_time': last_message_time
                })
        
        return FileResponse(
            path=filepath,
            filename=filename,
            media_type='text/csv'
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/export/messages")
async def export_messages_csv():
    """Export all messages to CSV"""
    try:
        # Create export directory
        os.makedirs("exports", exist_ok=True)
        
        filename = f"messages_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        filepath = os.path.join("exports", filename)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [
                'session_id', 'message', 'sender', 'timestamp', 'intent'
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for session_id, session_data in sessions.items():
                for message in session_data["messages"]:
                    writer.writerow({
                        'session_id': session_id,
                        'message': message["message"],
                        'sender': message["sender"],
                        'timestamp': message["timestamp"].isoformat(),
                        'intent': message.get("intent", "")
                    })
        
        return FileResponse(
            path=filepath,
            filename=filename,
            media_type='text/csv'
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/export/analytics")
async def export_analytics_csv():
    """Export analytics data to CSV"""
    try:
        # Create export directory
        os.makedirs("exports", exist_ok=True)
        
        filename = f"analytics_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        filepath = os.path.join("exports", filename)
        
        # Calculate analytics
        total_sessions = len(sessions)
        total_messages = sum(len(session["messages"]) for session in sessions.values())
        
        # Intent distribution
        intent_counts = {}
        for session_data in sessions.values():
            for message in session_data["messages"]:
                if message.get("intent"):
                    intent = message["intent"]
                    intent_counts[intent] = intent_counts.get(intent, 0) + 1
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['metric', 'value', 'timestamp']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            timestamp = datetime.datetime.now().isoformat()
            writer.writerow({'metric': 'total_sessions', 'value': total_sessions, 'timestamp': timestamp})
            writer.writerow({'metric': 'total_messages', 'value': total_messages, 'timestamp': timestamp})
            
            for intent, count in intent_counts.items():
                writer.writerow({'metric': f'intent_{intent}', 'value': count, 'timestamp': timestamp})
        
        return FileResponse(
            path=filepath,
            filename=filename,
            media_type='text/csv'
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/exports")
async def list_exports():
    """List all available CSV exports"""
    try:
        exports_dir = "exports"
        if not os.path.exists(exports_dir):
            return {"files": []}
        
        files = []
        for filename in os.listdir(exports_dir):
            if filename.endswith('.csv'):
                filepath = os.path.join(exports_dir, filename)
                stat = os.stat(filepath)
                files.append({
                    'filename': filename,
                    'size': stat.st_size,
                    'created_at': datetime.datetime.fromtimestamp(stat.st_ctime).isoformat(),
                    'download_url': f"/export/download/{filename}"
                })
        
        return {"files": sorted(files, key=lambda x: x['created_at'], reverse=True)}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/export/download/{filename}")
async def download_export(filename: str):
    """Download a specific CSV export file"""
    try:
        filepath = os.path.join("exports", filename)
        if not os.path.exists(filepath) or not filename.endswith('.csv'):
            raise HTTPException(status_code=404, detail="File not found")
        
        return FileResponse(
            path=filepath,
            filename=filename,
            media_type='text/csv'
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
