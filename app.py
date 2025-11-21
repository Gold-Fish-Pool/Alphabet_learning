from flask import Flask, render_template, url_for, jsonify, request
import os, json, requests
from jose import jwt
from functools import wraps


app = Flask(__name__)

######## Reading credentials from BTP

vcap_services = json.loads(os.getenv('VCAP_SERVICES', '{}'))
xsuaa_credentials = vcap_services.get('xsuaa', [{}])[0].get('credentials', {})


# NOTE: 🤔 Belongs to IMT Dev Canary dev space
# service instance = xsuaa-srv (created only to this)

#-------- To read dynamically from service bindings-------------
# client_id = xsuaa_credentials.get('clientid')
# client_secret = xsuaa_credentials.get('clientsecret')
# token_url = xsuaa_credentials.get('url', '') + '/oauth/token'
# verification_key = xsuaa_credentials.get('verificationkey')


#-------- Credentials for local dev, better to read via .env file -------------
client_id = "sb-xsuaa-srv!t18479"
client_secret = "e380ac81-a3e4-4915-8352-615128700d48$VjSwRxHpV3A-JyPuiI3r3qbRmWAXe-tPvwxc4HFqtB8="
token_url = "https://imt.authentication.sap.hana.ondemand.com"
verification_key = "-----BEGIN PUBLIC KEY-----MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAmsDnCrK72lxAUaEnC1lHfxEEZmuFjpKjb0Vn4DQrkX7HeBP9jmuAf0tYb3+dpw7d4JH3CMLTzRUEb8rAdTR7LMsevH94KVOIvJH2tteFVWykhERFs7kUotiGFXp/9IEpPB3j/s82ccArXGpJVVG/iCYR/zq8X7fAZGLZsVUKXoGdrXO0KlkDPdrLgWRBQubuX9z4uIbMh83CY1lXQM3qa1MiSOP3zZ7OyHbz0g4nzegB3GTS3VAYA3vRP3KU5LG65Nt1PlS4GFDZY/hNn3Fz0oFq5E+MXPm8lvWzXDQvisfwtxniJqRImA/fFiPG8yN8XA1/1wcNhiGQfDTRysfYzQIDAQAB-----END PUBLIC KEY-----"

########################################

# Fetch JWKS from XSUAA
jwks_url = token_url + '/token_keys'
jwks = requests.get(jwks_url).json()


def get_logged_in_user():
    auth_header = request.headers.get("Authorization")
    print('auth_header = ', auth_header)
    if not auth_header:
        return None

    token = auth_header.replace("Bearer ", "")

    try:
        decoded = jwt.decode(token, options={"verify_signature": False})
        return decoded.get("email")
    except:
        return None   


def auth_guard(required_scope = None):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            auth_header = request.headers.get('Authorization')
            # INFO: Identify the scopes the user is assigned with!
            print('auth_header = ', auth_header)

            if not auth_header or not auth_header.startswith('Bearer '):
                return jsonify({"error": "Missing or invalid Authorization header"}), 401
            
            token = auth_header.split(" ")[1]
            
            try:
                # Get key from JWKS
                header = jwt.get_unverified_header(token)
                key = next(k for k in jwks['keys'] if k['kid'] == header['kid'])

                # Decode token
                decoded = jwt.decode(token, key, algorithms=['RS256'], options={"verify_aud": False})
                # jwt.decode(token, key, algorithms=['RS256'], audience=claims['aud'][0])
                print('decoded = ', decoded)

                # Check scope if required
                if required_scope and required_scope not in decoded.get('scope', []):
                    return jsonify({"error": "Insufficient scope"}), 403

                return f(*args, **kwargs)
            except Exception as e:
                return jsonify({"error": str(e)}), 401
        return wrapper
    return decorator



alphabet_data = {
    'A': {'word': 'Apple', 'image': 'A.png'},
    'B': {'word': 'Ball', 'image': 'B.png'},
    'C': {'word': 'Cat', 'image': 'C.png'},
    'D': {'word': 'Deer', 'image': 'D.png'},
    'E': {'word': 'Elephant', 'image': 'E.png'},
    'F': {'word': 'Foot', 'image': 'F.png'},
    'G': {'word': 'Giraffe', 'image': 'G.png'},
    'H': {'word': 'Hat', 'image': 'H.png'},
    'I': {'word': 'Ice cream', 'image': 'I.png'},
    'J': {'word': 'Jellyfish', 'image': 'J.png'},
    'K': {'word': 'Kite', 'image': 'K.png'},
    'L': {'word': 'Lion', 'image': 'L.png'},
    'M': {'word': 'Mango', 'image': 'M.png'},
    'N': {'word': 'Nose', 'image': 'N.png'},
    'O': {'word': 'Onion', 'image': 'O.png'},
    'P': {'word': 'Potato', 'image': 'P.png'},
    'Q': {'word': 'Queen', 'image': 'Q.png'},
    'R': {'word': 'Rabbit', 'image': 'R.png'},
    'S': {'word': 'Spider', 'image': 'S.png'},
    'T': {'word': 'Tiger', 'image': 'T.png'},
    'U': {'word': 'Umbrella', 'image': 'U.png'},
    'V': {'word': 'Violin', 'image': 'V.png'},
    'W': {'word': 'Watch', 'image': 'W.png'},
    'X': {'word': 'X-ray', 'image': 'X.png'},
    'Y': {'word': 'Yak', 'image': 'Y.png'},
    'Z': {'word': 'Zebra', 'image': 'Z.png'}
}

@app.route('/')
def index():
    return render_template('index.html', alphabets=list(alphabet_data.keys()))

@app.route('/alphabet/<letter>')
def show_alphabet(letter):
    data = alphabet_data.get(letter.upper())
    if not data:
        data = {'word': 'Not Found', 'image': 'notfound.png'}
    # Use url_for to point to the static folder
    image_url = url_for('static', filename=f'images/{data["image"]}')
    return render_template('alphabet.html', letter=letter.upper(), data=data, image_url=image_url)

@app.route('/test')
@auth_guard(required_scope='uaa.resource')
def test_route():
    print('GET: /test')
    return jsonify({
        'status_code': 200,
        'details': 'Success!'
    })

# Endpoint to get the authToken for a user
@app.route('/token')
def get_token():

    try:
        response = requests.post(f'{token_url}/oauth/token', data = {
            'grant_type': 'client_credentials'
        }, auth=(client_id, client_secret))
        
        if response.status_code == 200:
            return jsonify(response.json(), 200)
        else:
            return jsonify({
                'error': 'Unable to get token',
                'status_code': response.status_code,
                'details': response.text
            }), response.status_code
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

# To showcase how to validate the user requests based on the available token
@app.route('/validate')
@auth_guard(required_scope = 'uaa.resource' )
def validate_token():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    if not token:
        return jsonify({"error": "No token provided"}), 401

    # Get header from token
    header = jwt.get_unverified_header(token)
    kid = header['kid']

    claims = jwt.get_unverified_claims(token)

    # Find matching key in JWKS
    key = next(k for k in jwks['keys'] if k['kid'] == kid)

    # Decode JWT using JWK
    decoded = jwt.decode(token, key, algorithms=['RS256'], audience=claims['aud'][0])
    return decoded



if __name__ == '__main__':
    app.run(
        debug=True,
        port = os.getenv('PORT', 8080),
        host='0.0.0.0'
    )
