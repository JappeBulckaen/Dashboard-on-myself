const dashboardAuth = (() => {
  let client = null;
  let authenticated = false;
  const button = document.getElementById('authButton');

  async function initialize(){
    if (!API_BASE) {
      button.hidden = true;
      return { configured: true, authenticated: true, mock: true };
    }

    const config = await api.getAuthConfig();
    if (!config.enabled) {
      button.hidden = false;
      button.disabled = true;
      button.textContent = 'Auth setup required';
      return { configured: false, authenticated: false, mock: false };
    }
    if (!window.auth0 || typeof window.auth0.createAuth0Client !== 'function') {
      throw new Error('The Auth0 browser SDK could not be loaded.');
    }

    const redirectUri = `${window.location.origin}${window.location.pathname}`;
    client = await window.auth0.createAuth0Client({
      domain: config.domain,
      clientId: config.client_id,
      authorizationParams: {
        audience: config.audience,
        redirect_uri: redirectUri
      },
      cacheLocation: 'memory'
    });

    const callbackParams = new URLSearchParams(window.location.search);
    if (callbackParams.has('error')) {
      const message = callbackParams.get('error_description') || callbackParams.get('error');
      window.history.replaceState({}, document.title, window.location.pathname);
      throw new Error(`Auth0 sign-in failed: ${message}`);
    }
    if (callbackParams.has('code') && callbackParams.has('state')) {
      await client.handleRedirectCallback();
      window.history.replaceState({}, document.title, window.location.pathname);
    }

    authenticated = await client.isAuthenticated();
    button.hidden = false;
    button.disabled = false;
    button.textContent = authenticated ? 'Sign out' : 'Sign in';
    return { configured: true, authenticated, mock: false };
  }

  async function getAccessToken(){
    if (!client || !authenticated) {
      throw new Error('Sign in before accessing your dashboard.');
    }
    return client.getTokenSilently();
  }

  button.addEventListener('click', async () => {
    if (!client) return;
    button.disabled = true;
    try {
      if (authenticated) {
        await client.logout({
          logoutParams: {
            returnTo: `${window.location.origin}${window.location.pathname}`
          }
        });
      } else {
        await client.loginWithRedirect();
      }
    } catch (error) {
      console.error(error);
      setStatus(`Authentication failed: ${error.message}`, true);
      button.disabled = false;
    }
  });

  return { initialize, getAccessToken };
})();

window.dashboardAuth = dashboardAuth;
