import { Routes, Route, useLocation } from "react-router-dom";
import { Nav } from "./components/Nav";
import { Hero } from "./components/Hero";
import { ScrollGhost, useGhostTravel } from "./components/ScrollGhost";
import { SmoothScroll } from "./components/SmoothScroll";
import { VideoShowcase } from "./components/VideoShowcase";
import { AgentStrip } from "./components/AgentStrip";
import { CommandOrbit } from "./components/CommandOrbit";
import { CoverageProof } from "./components/CoverageProof";
import { FeatureGrid } from "./components/FeatureGrid";
import { Deliverables } from "./components/Deliverables";
import { Footer } from "./components/Footer";
import { DocsPage } from "./components/DocsPage";
import { NotFoundPage, ServerErrorPage } from "./components/ErrorPage";
import { ErrorBoundary } from "./components/ErrorBoundary";

function HomePage() {
  const travel = useGhostTravel();
  return (
    <>
      <SmoothScroll />
      {travel && <ScrollGhost />}
      <Hero />
      <CommandOrbit />
      <CoverageProof />
      <FeatureGrid />
      <AgentStrip />
      <Deliverables />
      <VideoShowcase />
    </>
  );
}

function App() {
  const location = useLocation();

  return (
    <div className="flex min-h-screen flex-col bg-[var(--bg)]">
      <Nav />
      <main className="relative z-10 flex-1 border-b border-[var(--border)] bg-[var(--bg)]">
        <ErrorBoundary key={location.pathname}>
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/docs" element={<DocsPage />} />
            <Route path="/erro" element={<ServerErrorPage />} />
            <Route path="*" element={<NotFoundPage />} />
          </Routes>
        </ErrorBoundary>
      </main>
      <Footer />
    </div>
  );
}

export default App;
