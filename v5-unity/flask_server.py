import os
import json
import io
from flask import Flask, request, send_from_directory
from flask_cors import CORS
import pg_logger

app = Flask(__name__, static_folder='.')
CORS(app) # Enable CORS for all routes

@app.route('/web_exec_<name>.py')
@app.route('/LIVE_exec_<name>.py')
@app.route('/viz_interaction.py')
@app.route('/syntax_err_survey.py')
@app.route('/runtime_err_survey.py')
@app.route('/eureka_survey.py')
@app.route('/error_log.py')
def dummy_ok(name=None):
    return 'OK'

@app.route('/<path:filepath>')
def index(filepath):
    # This serves static files from the current directory
    return send_from_directory('.', filepath)

# Main execution route
@app.route('/web_exec_py2.py')
@app.route('/web_exec_py3.py')
@app.route('/LIVE_exec_py2.py')
@app.route('/LIVE_exec_py3.py')
def get_py_exec():
    out_s = io.StringIO()

    def json_finalizer(input_code, output_trace):
        ret = dict(code=input_code, trace=output_trace)
        json_output = json.dumps(ret, indent=None)
        out_s.write(json_output)

    # Extract parameters from query string (GET requests)
    options_json = request.args.get('options_json', '{}')
    user_script = request.args.get('user_script', '')
    raw_input_json = request.args.get('raw_input_json', '')

    try:
        options = json.loads(options_json)
    except json.JSONDecodeError:
        options = {'cumulative_mode': False, 'heap_primitives': False}

    pg_logger.exec_script_str_local(user_script,
                                    raw_input_json,
                                    options.get('cumulative_mode', False),
                                    options.get('heap_primitives', False),
                                    json_finalizer)

    return out_s.getvalue()

if __name__ == "__main__":
    # For local testing
    port = int(os.environ.get("PORT", 5566))
    # Use reloader if not in a production port environment
    app.run(host='0.0.0.0', port=port, debug=(os.environ.get('PORT') is None))
