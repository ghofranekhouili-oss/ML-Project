import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import { Layout } from "./components/Layout";
import { Dashboard } from "./pages/Dashboard";
import { DataPage } from "./pages/DataPage";
import { TrainingPage } from "./pages/TrainingPage";
import { ComparisonPage } from "./pages/ComparisonPage";
import ExperimentsPage from "./pages/ExperimentsPage";
import "./index.css";

function App() {
  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/data" element={<DataPage />} />
          <Route path="/training" element={<TrainingPage />} />
          <Route path="/comparison" element={<ComparisonPage />} />
          <Route path="/experiments" element={<ExperimentsPage />} />
        </Routes>
      </Layout>
    </Router>
  );
}

export default App;
