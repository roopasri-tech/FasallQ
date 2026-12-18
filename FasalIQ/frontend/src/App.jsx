import { Route, Routes } from 'react-router-dom';
import ProtectedRoute from './components/ProtectedRoute';
import AuthLayout from './layouts/AuthLayout';
import DashboardLayout from './layouts/DashboardLayout';
import PublicLayout from './layouts/PublicLayout';

import AdminDashboardPage from './pages/AdminDashboardPage';
import AdminLoginPage from './pages/AdminLoginPage';
import CropManagementPage from './pages/CropManagementPage';
import DatasetUploadPage from './pages/DatasetUploadPage';
import DemandSupplyPage from './pages/DemandSupplyPage';
import FarmDetailsPage from './pages/FarmDetailsPage';
import FarmerDashboard from './pages/FarmerDashboard';
import FarmerProfilePage from './pages/FarmerProfilePage';
import LandingPage from './pages/LandingPage';
import LoginPage from './pages/LoginPage';
import MarketDataManagementPage from './pages/MarketDataManagementPage';
import MarketIntelligencePage from './pages/MarketIntelligencePage';
import NotFoundPage from './pages/NotFoundPage';
import PriceTrendsPage from './pages/PriceTrendsPage';
import ProfitCalculatorPage from './pages/ProfitCalculatorPage';
import RecommendationHistoryPage from './pages/RecommendationHistoryPage';
import RecommendationsPage from './pages/RecommendationsPage';
import RegisterPage from './pages/RegisterPage';
import RiskAnalysisPage from './pages/RiskAnalysisPage';

export default function App() {
  return (
    <Routes>
      {/* Public Landing */}
      <Route element={<PublicLayout />}>
        <Route path="/" element={<LandingPage />} />
      </Route>

      {/* Authentication */}
      <Route element={<AuthLayout />}>
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/admin/login" element={<AdminLoginPage />} />
      </Route>

      {/* Shared Analytics & Farmer Workspace */}
      <Route element={<DashboardLayout />}>
        {/* Publicly browsable market analytics */}
        <Route path="/market-intelligence" element={<MarketIntelligencePage />} />
        <Route path="/price-trends" element={<PriceTrendsPage />} />
        <Route path="/demand-supply" element={<DemandSupplyPage />} />
        <Route path="/risk-analysis" element={<RiskAnalysisPage />} />

        {/* Protected Farmer Routes */}
        <Route
          path="/dashboard"
          element={
            <ProtectedRoute>
              <FarmerDashboard />
            </ProtectedRoute>
          }
        />
        <Route
          path="/profile"
          element={
            <ProtectedRoute>
              <FarmerProfilePage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/farms"
          element={
            <ProtectedRoute>
              <FarmDetailsPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/recommendations"
          element={
            <ProtectedRoute>
              <RecommendationsPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/profit-calculator"
          element={
            <ProtectedRoute>
              <ProfitCalculatorPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/history"
          element={
            <ProtectedRoute>
              <RecommendationHistoryPage />
            </ProtectedRoute>
          }
        />

        {/* Protected Admin Routes */}
        <Route
          path="/admin"
          element={
            <ProtectedRoute requireAdmin>
              <AdminDashboardPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/admin/crops"
          element={
            <ProtectedRoute requireAdmin>
              <CropManagementPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/admin/market-data"
          element={
            <ProtectedRoute requireAdmin>
              <MarketDataManagementPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/admin/datasets"
          element={
            <ProtectedRoute requireAdmin>
              <DatasetUploadPage />
            </ProtectedRoute>
          }
        />

        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  );
}
