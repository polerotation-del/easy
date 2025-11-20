// Enhanced JavaScript with smooth animations and interactions

// Smooth scroll for anchor links
document.addEventListener('DOMContentLoaded', function() {
  // Add smooth scrolling to all links with hash
  const smoothScrollLinks = document.querySelectorAll('a[href^="#"]');
  smoothScrollLinks.forEach(link => {
    link.addEventListener('click', function(e) {
      e.preventDefault();
      const target = document.querySelector(this.getAttribute('href'));
      if (target) {
        target.scrollIntoView({
          behavior: 'smooth',
          block: 'start'
        });
      }
    });
  });

  // Animate cards on scroll
  const animateOnScroll = () => {
    const cards = document.querySelectorAll('.card');
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry, index) => {
        if (entry.isIntersecting) {
          setTimeout(() => {
            entry.target.style.opacity = '1';
            entry.target.style.transform = 'translateY(0)';
          }, index * 100);
        }
      });
    }, {
      threshold: 0.1,
      rootMargin: '0px 0px -50px 0px'
    });

    cards.forEach(card => {
      card.style.opacity = '0';
      card.style.transform = 'translateY(30px)';
      card.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
      observer.observe(card);
    });
  };

  // Initialize animations
  animateOnScroll();

  // Add loading states to buttons
  const addLoadingStates = () => {
    const buttons = document.querySelectorAll('.btn');
    buttons.forEach(btn => {
      btn.addEventListener('click', function() {
        if (this.type === 'submit' || this.tagName === 'A') {
          const originalText = this.innerHTML;
          this.innerHTML = '<span style="margin-right: 8px;">⏳</span>Loading...';
          this.style.opacity = '0.7';
          this.style.pointerEvents = 'none';
          
          // Reset after a short delay (for better UX in case of quick redirects)
          setTimeout(() => {
            this.innerHTML = originalText;
            this.style.opacity = '1';
            this.style.pointerEvents = 'auto';
          }, 2000);
        }
      });
    });
  };

  addLoadingStates();

  // Add floating animation to hero elements
  const addFloatingAnimation = () => {
    const hero = document.querySelector('.hero');
    if (hero) {
      const elements = hero.querySelectorAll('h2, p, .btn');
      elements.forEach((el, index) => {
        el.style.animation = `fadeInUp 0.8s ease ${index * 0.2}s both`;
      });
    }
  };

  addFloatingAnimation();
});

// Enhanced Buy Now button logic
document.addEventListener('DOMContentLoaded', function() {
  var buyBtn = document.getElementById('buy-now-btn');
  var pwywInput = document.getElementById('pwyw-input');
  var qtySelect = document.querySelector('select[name="qty"]');
  
  if (buyBtn && pwywInput && qtySelect) {
    buyBtn.addEventListener('click', function(e) {
      var price = parseFloat(pwywInput.value);
      var qty = parseInt(qtySelect.value);
      var productPrice = parseFloat(document.querySelector('.price').textContent.replace(/[^\d.]/g, ''));
      var minThreshold = productPrice - 200;
      var maxThreshold = productPrice;
      
      if (!price || price < minThreshold || price > maxThreshold) {
        // Enhanced error display
        const feedback = document.getElementById('pwyw-feedback');
        feedback.innerHTML = `❌ Price must be between ₹${minThreshold} and ₹${maxThreshold}`;
        feedback.style.color = '#ef4444';
        feedback.style.background = 'rgba(239, 68, 68, 0.1)';
        feedback.style.padding = '8px 16px';
        feedback.style.borderRadius = '8px';
        feedback.style.display = 'inline-block';
        
        // Shake animation
        pwywInput.style.animation = 'shake 0.5s ease-in-out';
        setTimeout(() => {
          pwywInput.style.animation = '';
        }, 500);
        
        e.preventDefault();
        return false;
      }
      
      // Success feedback
      const feedback = document.getElementById('pwyw-feedback');
      feedback.innerHTML = '✅ Great choice!';
      feedback.style.color = '#10b981';
      feedback.style.background = 'rgba(16, 185, 129, 0.1)';
      
      document.getElementById('buy-now-price').value = price;
      document.getElementById('buy-now-qty').value = qty;
    });
  }
});

// Enhanced Pay What You Want input logic
document.addEventListener('DOMContentLoaded', function() {
  var pwywInput = document.getElementById('pwyw-input');
  var priceOverride = document.getElementById('price_override');
  var feedback = document.getElementById('pwyw-feedback');
  
  if (pwywInput && priceOverride && feedback) {
    var productPriceElement = document.querySelector('.price');
    if (productPriceElement) {
      var productPrice = parseFloat(productPriceElement.textContent.replace(/[^\d.]/g, ''));
      var minThreshold = productPrice - 200;
      var maxThreshold = productPrice;
      
      pwywInput.addEventListener('input', function() {
        var val = parseFloat(pwywInput.value);
        
        if (!val) {
          feedback.innerHTML = 'Enter your desired price';
          feedback.style.color = '#718096';
          feedback.style.background = 'transparent';
          priceOverride.value = '';
        } else if (val < minThreshold) {
          feedback.innerHTML = `Not accepted`;
          feedback.style.color = '#ef4444';
          feedback.style.background = 'rgba(239, 68, 68, 0.1)';
          feedback.style.padding = '8px 16px';
          feedback.style.borderRadius = '8px';
          feedback.style.display = 'inline-block';
          priceOverride.value = '';
          
          // Add error styling to input
          pwywInput.style.borderColor = '#ef4444';
          pwywInput.style.background = 'rgba(239, 68, 68, 0.05)';
        } else if (val > maxThreshold) {
          feedback.innerHTML = `❌ Maximum allowed: ₹${maxThreshold}`;
          feedback.style.color = '#ef4444';
          feedback.style.background = 'rgba(239, 68, 68, 0.1)';
          feedback.style.padding = '8px 16px';
          feedback.style.borderRadius = '8px';
          feedback.style.display = 'inline-block';
          priceOverride.value = '';
          
          // Add error styling to input
          pwywInput.style.borderColor = '#ef4444';
          pwywInput.style.background = 'rgba(239, 68, 68, 0.05)';
        } else {
          feedback.innerHTML = '🎉 Perfect! Deal accepted!';
          feedback.style.color = '#10b981';
          feedback.style.background = 'rgba(16, 185, 129, 0.1)';
          feedback.style.padding = '8px 16px';
          feedback.style.borderRadius = '8px';
          feedback.style.display = 'inline-block';
          priceOverride.value = val;
          
          // Add success styling to input
          pwywInput.style.borderColor = '#10b981';
          pwywInput.style.background = 'rgba(16, 185, 129, 0.05)';
          
          // Add celebration effect
          setTimeout(() => {
            feedback.innerHTML = 'Ready to add to cart!';
          }, 1500);
        }
      });
      
      // Reset input styling on focus
      pwywInput.addEventListener('focus', function() {
        pwywInput.style.borderColor = '#667eea';
        pwywInput.style.background = 'rgba(255, 255, 255, 0.9)';
      });
    }
  }
});

// Enhanced reverse bid functionality
async function reverseBid(productId) {
  const input = document.getElementById('bid-input');
  const out = document.getElementById('bid-result');
  const bid = parseFloat(input.value || '0');

  if (!bid || bid <= 0) {
    out.innerHTML = ' Enter a valid amount.';
    out.style.color = '#f59e0b';
    return;
  }

  // Add loading state
  out.innerHTML = ' Processing your bid...';
  out.style.color = '#6b7280';

  try {
    const res = await fetch('/api/reverse_bid', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ product_id: productId, bid })
    });

    const data = await res.json();
    
    if (data.accepted) {
      out.innerHTML = ' Bid accepted! ' + (data.message || 'You got a great deal!');
      out.style.color = '#10b981';
      out.style.background = 'rgba(16, 185, 129, 0.1)';
      out.style.padding = '12px 16px';
      out.style.borderRadius = '8px';
      
      // Pre-fill hidden field so "Add to cart" uses the accepted price
      const hidden = document.getElementById('price_override');
      if (hidden) hidden.value = bid;
      
      // Add celebration animation
      out.style.animation = 'pulse 0.5s ease-in-out';
    } else {
      out.innerHTML = ' Bid not accepted. ' + (data.message || 'Try a higher amount.');
      out.style.color = '#ef4444';
      out.style.background = 'rgba(239, 68, 68, 0.1)';
      out.style.padding = '12px 16px';
      out.style.borderRadius = '8px';
    }
  } catch (error) {
    out.innerHTML = ' Something went wrong. Please try again.';
    out.style.color = '#ef4444';
  }
}
window.reverseBid = reverseBid;

// Add custom CSS animations
const customStyles = `
<style>
@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes shake {
  0%, 100% { transform: translateX(0); }
  10%, 30%, 50%, 70%, 90% { transform: translateX(-5px); }
  20%, 40%, 60%, 80% { transform: translateX(5px); }
}

@keyframes pulse {
  0% { transform: scale(1); }
  50% { transform: scale(1.05); }
  100% { transform: scale(1); }
}

@keyframes slideInRight {
  from {
    opacity: 0;
    transform: translateX(30px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

@keyframes slideInLeft {
  from {
    opacity: 0;
    transform: translateX(-30px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

@keyframes bounceIn {
  0% {
    opacity: 0;
    transform: scale(0.3);
  }
  50% {
    opacity: 1;
    transform: scale(1.05);
  }
  70% {
    transform: scale(0.9);
  }
  100% {
    opacity: 1;
    transform: scale(1);
  }
}

/* Hover effects for cards */
.card {
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}

.card:hover {
  transform: translateY(-8px) scale(1.02);
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
}

/* Button hover effects */
.btn {
  position: relative;
  overflow: hidden;
}

.btn::after {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  width: 0;
  height: 0;
  background: rgba(255, 255, 255, 0.3);
  border-radius: 50%;
  transform: translate(-50%, -50%);
  transition: width 0.3s, height 0.3s;
}

.btn:active::after {
  width: 300px;
  height: 300px;
}

/* Smooth transitions for form elements */
input, select, textarea {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

input:focus, select:focus, textarea:focus {
  transform: scale(1.02);
  box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
}

/* Navigation scroll effect */
.nav {
  transition: all 0.3s ease;
}

.nav.scrolled {
  background: rgba(255, 255, 255, 0.98);
  backdrop-filter: blur(25px);
  box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1);
}

/* Loading spinner for buttons */
@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading::before {
  content: '';
  display: inline-block;
  width: 16px;
  height: 16px;
  border: 2px solid transparent;
  border-top: 2px solid currentColor;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
  margin-right: 8px;
}

/* Alert animations */
.alert {
  animation: slideInRight 0.5s ease-out;
  transition: all 0.3s ease;
}

.alert:hover {
  transform: translateX(-5px);
  box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1);
}

/* Badge animations */
.badge {
  transition: all 0.3s ease;
  animation: bounceIn 0.6s ease-out;
}

.badge:hover {
  transform: scale(1.05);
  box-shadow: 0 5px 15px rgba(0, 0, 0, 0.2);
}

/* Price animation */
.price {
  transition: all 0.3s ease;
}

.price:hover {
  transform: scale(1.05);
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}
</style>
`;

// Inject custom styles
document.addEventListener('DOMContentLoaded', function() {
  document.head.insertAdjacentHTML('beforeend', customStyles);
  
  // Add scroll effect to navigation
  const nav = document.querySelector('.nav');
  if (nav) {
    window.addEventListener('scroll', function() {
      if (window.scrollY > 50) {
        nav.classList.add('scrolled');
      } else {
        nav.classList.remove('scrolled');
      }
    });
  }
  
  // Add click ripple effect to buttons
  const addRippleEffect = () => {
    const buttons = document.querySelectorAll('.btn');
    buttons.forEach(button => {
      button.addEventListener('click', function(e) {
        const ripple = document.createElement('div');
        const rect = this.getBoundingClientRect();
        const size = Math.max(rect.width, rect.height);
        const x = e.clientX - rect.left - size / 2;
        const y = e.clientY - rect.top - size / 2;
        
        ripple.style.cssText = `
          position: absolute;
          width: ${size}px;
          height: ${size}px;
          left: ${x}px;
          top: ${y}px;
          background: rgba(255, 255, 255, 0.4);
          border-radius: 50%;
          transform: scale(0);
          animation: ripple 0.6s ease-out;
          pointer-events: none;
        `;
        
        this.style.position = 'relative';
        this.style.overflow = 'hidden';
        this.appendChild(ripple);
        
        setTimeout(() => {
          ripple.remove();
        }, 600);
      });
    });
  };
  
  addRippleEffect();
  
  // Add parallax effect to hero section
  const hero = document.querySelector('.hero');
  if (hero) {
    window.addEventListener('scroll', function() {
      const scrolled = window.pageYOffset;
      const rate = scrolled * -0.5;
      hero.style.transform = `translateY(${rate}px)`;
    });
  }
  
  // Add stagger animation to grid items
  const addStaggerAnimation = () => {
    const grids = document.querySelectorAll('.grid.cards');
    grids.forEach(grid => {
      const cards = grid.querySelectorAll('.card');
      cards.forEach((card, index) => {
        card.style.animationDelay = `${index * 0.1}s`;
        card.classList.add('animate-in');
      });
    });
  };
  
  addStaggerAnimation();
});

// Add ripple animation keyframes
const rippleKeyframes = `
@keyframes ripple {
  to {
    transform: scale(2);
    opacity: 0;
  }
}
`;

document.head.insertAdjacentHTML('beforeend', `<style>${rippleKeyframes}</style>`);