/**
 * Logger personnalisé avec couleurs et niveaux
 */

const colors = {
  reset: '\x1b[0m',
  red: '\x1b[31m',
  green: '\x1b[32m',
  yellow: '\x1b[33m',
  blue: '\x1b[34m',
  magenta: '\x1b[35m',
  cyan: '\x1b[36m',
  gray: '\x1b[90m',
};

class Logger {
  constructor(context = 'App') {
    this.context = context;
  }

  _format(level, message, color) {
    const timestamp = new Date().toLocaleTimeString();
    const prefix = `${colors.gray}[${timestamp}]${colors.reset} ${color}[${level}]${colors.reset}`;
    const ctx = `${colors.cyan}[${this.context}]${colors.reset}`;
    return `${prefix} ${ctx} ${message}`;
  }

  info(message) {
    console.log(this._format('INFO', message, colors.blue));
  }

  success(message) {
    console.log(this._format('SUCCESS', message, colors.green));
  }

  warn(message) {
    console.warn(this._format('WARN', message, colors.yellow));
  }

  error(message, error) {
    console.error(this._format('ERROR', message, colors.red));
    if (error) {
      console.error(colors.red + error.stack + colors.reset);
    }
  }

  debug(message) {
    if (process.env.DEBUG === 'true') {
      console.log(this._format('DEBUG', message, colors.magenta));
    }
  }

  banner(title) {
    const line = '═'.repeat(title.length + 4);
    console.log(`\n${colors.cyan}╔${line}╗${colors.reset}`);
    console.log(`${colors.cyan}║  ${colors.green}${title}${colors.cyan}  ║${colors.reset}`);
    console.log(`${colors.cyan}╚${line}╝${colors.reset}\n`);
  }
}

export default Logger;