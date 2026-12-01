import AdminDashboard from "./components/AdminDashboard"
import UserDashboard from "./components/UserDashboard"
import FrameworkUpload from "./components/FrameworkUpload"
import VersionManagement from "./components/VersionManagement"
import { BrowserRouter, Routes, Route } from "react-router-dom"

import Dashboard from "./components/Dashboard"
import Login from "./components/Login"

import "./App.css"

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/login" element={<Login />} />
        <Route path="/admin-dashboard" element={<AdminDashboard />} />
        <Route path="/user-dashboard" element={<UserDashboard />} />
        <Route path="/admin-framework-upload" element={<FrameworkUpload />} />
        <Route path="/admin-version-management" element={<VersionManagement />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App