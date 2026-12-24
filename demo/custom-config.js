// @license magnet:?xt=urn:btih:1f739d935676111cfff4b4693e3816e664797050&dn=gpl-3.0.txt GPL-3.0-or-later
config.websocket = 'ws://localhost:8123/xmpp-websocket';
config.bosh = 'http://localhost:8123/http-bind';
config.bridgeChannel = { ...(config.bridgeChannel || {}), preferSctp: true };
config.resolution = 720;
config.hideConferenceSubject = false;
config.disableThirdPartyRequests = true;
config.disableSelfView = true;
config.giphy = { enabled: false };
// @license-end
