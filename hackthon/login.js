
    // === Particles Background ===
    const bg = document.querySelector('.animated-background');
    for (let i = 0; i < 30; i++) {
      const particle = document.createElement('div');
      particle.classList.add('particle');
      particle.style.left = Math.random() * 100 + "vw";
      particle.style.animationDuration = 5 + Math.random() * 10 + "s";
      particle.style.opacity = Math.random();
      bg.appendChild(particle);
    }

    // === Custom Cursor Glow ===
    

    // === Ripple Effect on Buttons ===
    document.querySelectorAll("button").forEach(btn => {
      btn.addEventListener("click", function(e) {
        const ripple = document.createElement("span");
        ripple.classList.add("ripple");
        ripple.style.left = (e.clientX - btn.getBoundingClientRect().left) + "px";
        ripple.style.top = (e.clientY - btn.getBoundingClientRect().top) + "px";
        btn.appendChild(ripple);
        setTimeout(() => ripple.remove(), 600);
      });
    });

    // === Form Validation Shake Effect ===
    const form = document.getElementById("loginForm");
    form.addEventListener("submit", function(e) {
      e.preventDefault();
      const email = document.getElementById("email");
      const pass = document.getElementById("password");

      if (!email.value || !pass.value) {
        form.classList.add("shake");
        setTimeout(() => form.classList.remove("shake"), 400);
      } else {
        alert("✅ Login Successful (Demo)");
      }
    });

    // === Enter key shortcut ===
    document.addEventListener("keydown", e => {
      if (e.key === "Enter") {
        form.dispatchEvent(new Event("submit"));
      }
    });