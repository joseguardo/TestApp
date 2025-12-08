import BubblesBackground from './BubblesBackground';
import './Home.css';

function Home({ onGetStarted }) {
  return (
    <div className="home-screen">
      {/* Floating Bubbles */}
      <BubblesBackground variant="default" interactive={true} />

      {/* Hero Content */}
      <div className="home-content">
        <h1 className="home-title">Work Smarter, not Harder!</h1>

        <p className="home-tagline">
          Why waste time formatting the same document over and over again if you can simply load up your template and let AI do its magic?
        </p>

        <button className="home-cta" onClick={onGetStarted}>
          Get Started
          <span className="arrow">→</span>
        </button>
      </div>
    </div>
  );
}

export default Home;
