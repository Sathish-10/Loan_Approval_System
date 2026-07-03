#!/usr/bin/env python3
"""
Web Server - Serves UI for Loan Approval System
"""

import http.server
import socketserver
import os
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

PORT = 3000
DIRECTORY = os.path.dirname(os.path.abspath(__file__))


class LoanApprovalWebHandler(http.server.SimpleHTTPRequestHandler):
    """Custom HTTP handler for loan approval web UI"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def do_GET(self):
        """Handle GET requests"""
        # Route /ui to main form
        if self.path == '/ui':
            self.path = '/ui/pages/loan_application_form.html'
        # Route /dashboard to dashboard
        elif self.path == '/dashboard':
            self.path = '/ui/pages/dashboard.html'
        # Route root to form
        elif self.path == '/' or self.path == '/ui.html':
            self.path = '/ui/pages/loan_application_form.html'

        super().do_GET()

    def end_headers(self):
        """Add CORS and security headers"""
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('X-Frame-Options', 'SAMEORIGIN')
        super().end_headers()

    def do_OPTIONS(self):
        """Handle OPTIONS requests"""
        self.send_response(200)
        self.end_headers()

    def log_message(self, format, *args):
        """Override logging for cleaner output"""
        logger.info(format % args)


def main():
    """Start web server"""
    handler = LoanApprovalWebHandler
    with socketserver.TCPServer(("", PORT), handler) as httpd:
        logger.info("=" * 60)
        logger.info("✅ Web Server Started")
        logger.info(f"   URL: http://localhost:{PORT}")
        logger.info(f"   Serving from: {DIRECTORY}")
        logger.info("   Press Ctrl+C to stop")
        logger.info("=" * 60)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            logger.info("🛑 Web Server Stopped")


if __name__ == '__main__':
    main()
