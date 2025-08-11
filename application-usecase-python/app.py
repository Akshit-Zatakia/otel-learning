from random import randint
from flask import Flask, request
import logging

# OpenTelemetry imports - these should work after proper installation
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.instrumentation.flask import FlaskInstrumentor

# Configure the tracer
trace.set_tracer_provider(TracerProvider())
tracer = trace.get_tracer(__name__)

# Add console exporter
trace.get_tracer_provider().add_span_processor(
    BatchSpanProcessor(ConsoleSpanExporter())
)

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Instrument Flask automatically
FlaskInstrumentor().instrument_app(app)

@app.route("/rolldice")
def roll_dice():
    # Manual span creation
    with tracer.start_as_current_span("roll_dice_operation"):
        player = request.args.get('player', default=None, type=str)
        result = str(roll())
        if player:
            logger.warning("%s is rolling the dice: %s", player, result)
        else:
            logger.warning("Anonymous player is rolling the dice: %s", result)
        return result

def roll():
    with tracer.start_as_current_span("dice_roll"):
        return randint(1, 6)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)
