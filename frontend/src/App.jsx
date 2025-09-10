// src/App.jsx
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar'; // Import the new Navbar component

import HomePage from './pages/HomePage';
import ChatbotPage from './pages/ChatbotPage';
import WeatherPage from './pages/WeatherPage';
import MarketPricePage from './pages/MarketPricePage';

function App() {
  return (
    <Router>
      <Navbar /> {/* Place the Navbar here */}
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/chatbot" element={<ChatbotPage />} />
        <Route path="/weather" element={<WeatherPage />} />
        <Route path="/market" element={<MarketPricePage />} />
      </Routes>
    </Router>
  );
}

export default App;