# Store Management System

A comprehensive store management system built with React, TypeScript, Node.js, Express, and SQLite. This application provides complete inventory management, sales tracking, analytics, and a modern user interface for managing your store operations.

## Features

### 🏪 Complete Store Management
- **Product Management**: Add, edit, delete, and organize products with categories
- **Inventory Tracking**: Real-time stock levels with low stock alerts
- **Sales Processing**: Point-of-sale system with multiple payment methods
- **Analytics Dashboard**: Comprehensive reporting and data visualization
- **User Authentication**: Secure login system with role-based access

### 📊 Key Capabilities
- **Dashboard**: Overview of key metrics, low stock alerts, and recent activities
- **Product Catalog**: Full CRUD operations with image uploads and categorization
- **Sales Management**: Complete sales workflow with cart functionality
- **Analytics**: Charts and reports for sales trends, category distribution, and inventory health
- **Settings**: User profile, store configuration, and category management

### 🛠 Technical Features
- **Responsive Design**: Works seamlessly on desktop, tablet, and mobile devices
- **Modern UI**: Clean, professional interface built with Tailwind CSS
- **Real-time Updates**: Live data synchronization across all components
- **Image Management**: Product image upload and display functionality
- **Data Visualization**: Interactive charts and graphs using Recharts

## Tech Stack

### Frontend
- **React 18** with TypeScript
- **React Router** for navigation
- **Tailwind CSS** for styling
- **Lucide React** for icons
- **Recharts** for data visualization
- **React Hot Toast** for notifications
- **Axios** for API communication

### Backend
- **Node.js** with Express.js
- **SQLite** database with SQL queries
- **JWT** authentication
- **Multer** for file uploads
- **bcryptjs** for password hashing
- **CORS** enabled for cross-origin requests

## Quick Start

### Prerequisites
- Node.js (v16 or higher)
- npm or yarn

### Installation

1. **Clone or download the project**
   ```bash
   cd store-management-system
   ```

2. **Install backend dependencies**
   ```bash
   npm install
   ```

3. **Install frontend dependencies**
   ```bash
   cd client
   npm install
   cd ..
   ```

4. **Start the application**
   ```bash
   # Start both backend and frontend
   npm run dev
   
   # Or start them separately:
   # Backend only: npm run server
   # Frontend only: npm run client
   ```

5. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:5000

### Default Login Credentials
- **Username**: admin
- **Password**: admin123

## Project Structure

```
store-management-system/
├── client/                 # React frontend
│   ├── public/
│   ├── src/
│   │   ├── components/     # Reusable UI components
│   │   ├── contexts/       # React context providers
│   │   ├── pages/          # Main application pages
│   │   ├── services/       # API service functions
│   │   ├── types/          # TypeScript type definitions
│   │   └── App.tsx         # Main application component
│   ├── package.json
│   └── tailwind.config.js
├── uploads/                # Product image storage
├── server.js               # Express backend server
├── store.db               # SQLite database (created automatically)
├── package.json
└── README.md
```

## API Endpoints

### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/register` - User registration

### Products
- `GET /api/products` - Get all products (with filters)
- `GET /api/products/:id` - Get single product
- `POST /api/products` - Create new product
- `PUT /api/products/:id` - Update product
- `DELETE /api/products/:id` - Delete product

### Categories
- `GET /api/categories` - Get all categories
- `POST /api/categories` - Create new category

### Sales
- `GET /api/sales` - Get all sales (with date filters)
- `POST /api/sales` - Create new sale

### Dashboard
- `GET /api/dashboard/stats` - Get dashboard statistics

## Database Schema

The application uses SQLite with the following main tables:

- **users**: User accounts and authentication
- **products**: Product catalog with inventory
- **categories**: Product categorization
- **sales**: Sales transactions
- **sale_items**: Individual items within sales

## Features in Detail

### Product Management
- Complete CRUD operations for products
- Image upload and management
- Category assignment and filtering
- Stock quantity tracking with alerts
- SKU and barcode support
- Cost and pricing management

### Sales System
- Interactive point-of-sale interface
- Product search and selection
- Shopping cart functionality
- Multiple payment methods
- Customer information capture
- Automatic inventory updates

### Analytics Dashboard
- Sales trend visualization
- Category distribution charts
- Payment method analysis
- Top products by value
- Inventory health monitoring
- Key performance indicators

### User Interface
- Responsive design for all screen sizes
- Modern, clean aesthetic
- Intuitive navigation
- Real-time notifications
- Loading states and error handling
- Accessible components

## Customization

### Adding New Features
The application is built with modularity in mind. You can easily:
- Add new pages by creating components in `client/src/pages/`
- Extend the API by adding routes in `server.js`
- Modify the database schema by updating the initialization code
- Customize the UI by modifying Tailwind classes

### Configuration
- Database: SQLite file location can be changed in `server.js`
- Authentication: JWT secret and expiration in environment variables
- File uploads: Configure upload directory and file size limits
- API URL: Update in `client/src/services/api.ts`

## Production Deployment

### Environment Variables
Create a `.env` file for production:
```
NODE_ENV=production
JWT_SECRET=your-secure-secret-key
PORT=5000
```

### Build for Production
```bash
# Build frontend
cd client
npm run build
cd ..

# Start production server
npm start
```

### Deployment Options
- **Heroku**: Ready for Heroku deployment with Procfile
- **DigitalOcean**: Works with App Platform or Droplets
- **AWS**: Compatible with EC2, Elastic Beanstalk, or Lambda
- **Netlify/Vercel**: Frontend can be deployed separately with API backend elsewhere

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For questions or issues:
1. Check the documentation above
2. Review the code comments
3. Create an issue in the repository
4. Contact the development team

## Acknowledgments

- Built with modern web technologies
- UI inspired by contemporary dashboard designs
- Icons provided by Lucide React
- Charts powered by Recharts library

---

**Note**: This is a demonstration application. For production use, consider additional security measures, data validation, and error handling based on your specific requirements.