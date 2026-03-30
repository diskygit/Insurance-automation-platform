// ============================================
// CONFIGURATION FILE
// Edit this file to change settings
// ============================================

const CONFIG = {
  // n8n Webhook URL - CHANGE THIS TO YOUR WEBHOOK URL
  // n8n Webhook URL - CHANGE THIS TO YOUR WEBHOOK URL
  // webhookUrl: 'https://smarttouch.ngrok.dev/webhook/motor', // n8n
  webhookUrl: '/proxy/n8n/motor',
  documentServerUrl: 'https://preacquisitively-unparenthetical-estell.ngrok-free.dev',                 // Node server for file save
  
  // Upload format (base64, formdata, or multipart)
  uploadFormat: 'base64',
  
  // Branding
  brandName: 'AI Insurance Assistant',
  companyName: 'Smart-Touch',
  
  // Welcome message
  welcomeMessage: "Welcome! I'm your AI insurance assistant. Let me help you get your insurance quote in minutes.",
  
  // File upload settings
  maxFileSize: 10 * 1024 * 1024, // 10MB in bytes
  allowedFileTypes: ['image/jpeg', 'image/jpg', 'image/png', 'application/pdf'],
  
  // UI Settings
  theme: {
    primaryColor: '#8B5CF6', // Purple 500
    secondaryColor: '#06b6d4', // Cyan 500
    successColor: '#10b981', // Emerald 500
    errorColor: '#ef4444', // Red 500
    backgroundColor: '#F8FAFC' // Slate 50 (Light)
  },
  
  // Typing animation speed (milliseconds)
  typingSpeed: {
    min: 1000,
    max: 1500
  },
  
  // Auto-scroll behavior
  smoothScroll: true,
  
  // Development mode (shows console logs)
  debugMode: true
};

// Export for use in other files
if (typeof module !== 'undefined' && module.exports) {
  module.exports = CONFIG;
}