import { useState, useEffect, useRef } from 'react';
import './BubblesBackground.css';

function BubblesBackground({ variant = 'default', interactive = true }) {
  const [mousePos, setMousePos] = useState({ x: 0, y: 0 });
  const [bubbles, setBubbles] = useState([]);
  const containerRef = useRef(null);

  // Configure bubble count based on variant
  const bubbleCount = variant === 'subtle' ? 12 : 20;

  // Generate random bubbles on mount
  useEffect(() => {
    const generateBubbles = () => {
      const newBubbles = [];
      const colors = ['color-1', 'color-2', 'color-3', 'color-4', 'color-5', 'color-6'];

      for (let i = 0; i < bubbleCount; i++) {
        newBubbles.push({
          id: i,
          x: Math.random() * 100,
          y: Math.random() * 100,
          size: Math.random() * 60 + 20, // 20-80px
          delay: Math.random() * 5,
          duration: Math.random() * 10 + 15, // 15-25s
          initialX: Math.random() * 100,
          initialY: Math.random() * 100,
          color: colors[Math.floor(Math.random() * colors.length)], // Random color
        });
      }

      setBubbles(newBubbles);
    };

    generateBubbles();
  }, [bubbleCount]);

  // Track mouse position (only if interactive)
  useEffect(() => {
    if (!interactive) return;

    const handleMouseMove = (e) => {
      if (containerRef.current) {
        const rect = containerRef.current.getBoundingClientRect();
        setMousePos({
          x: ((e.clientX - rect.left) / rect.width) * 100,
          y: ((e.clientY - rect.top) / rect.height) * 100,
        });
      }
    };

    window.addEventListener('mousemove', handleMouseMove);
    return () => window.removeEventListener('mousemove', handleMouseMove);
  }, [interactive]);

  return (
    <div
      className={`bubbles-background ${variant}`}
      ref={containerRef}
    >
      {bubbles.map((bubble) => {
        // Calculate distance from mouse to bubble (only if interactive)
        let offsetX = 0;
        let offsetY = 0;

        if (interactive) {
          const dx = mousePos.x - bubble.x;
          const dy = mousePos.y - bubble.y;
          const distance = Math.sqrt(dx * dx + dy * dy);
          const maxDistance = 30; // Maximum influence distance

          // Calculate repulsion
          if (distance < maxDistance && distance > 0) {
            const force = (maxDistance - distance) / maxDistance;
            offsetX = -(dx / distance) * force * 15;
            offsetY = -(dy / distance) * force * 15;
          }
        }

        return (
          <div
            key={bubble.id}
            className={`bubble ${bubble.color}`}
            style={{
              left: `${bubble.x}%`,
              top: `${bubble.y}%`,
              width: `${bubble.size}px`,
              height: `${bubble.size}px`,
              animationDelay: `${bubble.delay}s`,
              animationDuration: `${bubble.duration}s`,
              transform: `translate(${offsetX}%, ${offsetY}%)`,
            }}
          />
        );
      })}
    </div>
  );
}

export default BubblesBackground;
