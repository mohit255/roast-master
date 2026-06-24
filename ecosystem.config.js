module.exports = {
  apps: [
    {
      name: "rost",
      script: "venv/bin/python",
      args: "main.py",
      interpreter: "none",
      watch: false,
      autorestart: true,
      env_file: ".env",
    },
  ],
};
