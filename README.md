# 🚗 Cab Booking Management API

Production-ready FastAPI backend for comprehensive cab booking and driver management system.

## 🚀 Features

- **Driver Management** - Complete CRUD operations for drivers
- **Vehicle Management** - Vehicle registration and tracking
- **Trip Management** - Real-time trip booking and tracking
- **Financial Management** - Wallet, payments, and earnings
- **Admin Dashboard** - Analytics and reporting
- **Mobile Driver API** - Dedicated endpoints for driver mobile app
- **Real-time Analytics** - Dashboard statistics and reports

## 🛠 Tech Stack

- **Backend**: Python 3.8+ with FastAPI
- **Database**: PostgreSQL (Supabase)
- **ORM**: SQLAlchemy
- **Validation**: Pydantic
- **Server**: Uvicorn
- **Documentation**: Auto-generated OpenAPI/Swagger

## 📋 Prerequisites

- Python 3.8+
- PostgreSQL database (Supabase account)
- pip package manager

## ⚡ Quick Start

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/cab-booking-api.git
cd cab-booking-api
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Environment setup**
```bash
cp .env.example .env
# Edit .env with your Supabase database URL
```

4. **Run the application**
```bash
uvicorn app.main:app --reload
```

5. **Access the API**
- API: http://localhost:8000
- Documentation: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

## 🗄️ Database Schema

The system uses 7 main tables:

- `drivers` - Driver information and profiles
- `vehicles` - Vehicle details linked to drivers  
- `trips` - Trip records and tracking
- `trip_driver_requests` - Trip assignment requests
- `payment_transactions` - Payment records
- `wallet_transactions` - Driver wallet transactions
- `vehicle_tariff_config` - Pricing configuration

## 📚 API Endpoints

### 👨‍💼 Driver Management
- `GET /api/drivers` - Get all drivers
- `POST /api/drivers` - Create new driver
- `PUT /api/drivers/{driver_id}` - Update driver
- `DELETE /api/drivers/{driver_id}` - Deactivate driver
- `POST /api/drivers/{driver_id}/verify-kyc` - Verify KYC

### 🚙 Vehicle Management
- `GET /api/vehicles` - Get all vehicles
- `POST /api/vehicles` - Create new vehicle
- `PUT /api/vehicles/{vehicle_id}` - Update vehicle
- `DELETE /api/vehicles/{vehicle_id}` - Deactivate vehicle

### 🛣️ Trip Management
- `GET /api/trips` - Get all trips
- `POST /api/trips` - Create new trip
- `PUT /api/trips/{trip_id}` - Update trip
- `POST /api/trips/{trip_id}/complete` - Complete trip
- `POST /api/trips/{trip_id}/cancel` - Cancel trip

### 💰 Financial Management
- `POST /api/wallet/add-money` - Add money to driver wallet
- `GET /api/wallet/driver/{driver_id}/balance` - Get wallet balance
- `GET /api/payments/driver/{driver_id}` - Get driver payments

### 📊 Dashboard & Analytics
- `GET /api/dashboard/stats` - Dashboard statistics
- `GET /api/reports/daily` - Daily reports
- `GET /api/analytics/overview` - System overview

### 📱 Mobile Driver API
- `POST /api/driver/login` - Driver authentication
- `GET /api/driver/{driver_id}/trips/pending` - Pending trips
- `POST /api/driver/trip/respond` - Accept/Reject trips
- `GET /api/driver/{driver_id}/earnings/today` - Today's earnings

## 🔧 Configuration

### Environment Variables

Create a `.env` file with:

```env
DATABASE_URL=postgresql://postgres:password@host:5432/database
```

### Supabase Setup

1. Create a Supabase project
2. Get your database connection string from Settings → Database
3. Update the `DATABASE_URL` in your `.env` file

## 📖 API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🧪 Testing

Test the API endpoints:

```bash
# Health check
curl http://localhost:8000/health

# Get all drivers
curl http://localhost:8000/api/drivers

# Create a new driver
curl -X POST http://localhost:8000/api/drivers \
  -H "Content-Type: application/json" \
  -d '{"name": "John Doe", "phone_number": "9876543210"}'
```

## 🏗️ Project Structure

```
cab_ap/
├── app/
│   ├── main.py              # FastAPI application entry point
│   ├── database.py          # Database configuration
│   ├── dependencies.py      # Dependency injection
│   ├── models/              # SQLAlchemy database models
│   │   ├── driver.py
│   │   ├── vehicle.py
│   │   ├── trip.py
│   │   └── ...
│   ├── routers/             # API route handlers
│   │   ├── cab_api.py       # Main API endpoints
│   │   └── driver_mobile_api.py
│   └── schemas/             # Pydantic response models
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variables template
└── README.md               # This file
```

## 🚀 Deployment

### Using Docker (Optional)

```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Using Railway/Heroku

1. Connect your GitHub repository
2. Set environment variables
3. Deploy automatically

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Email: support@yourcompany.com

## 🎯 Roadmap

- [ ] Real-time notifications
- [ ] Payment gateway integration
- [ ] GPS tracking
- [ ] Driver ratings system
- [ ] Multi-language support
- [ ] Mobile app integration

---

**Built with ❤️ using FastAPI and Supabase**