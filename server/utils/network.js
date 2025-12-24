/**
 * Utilitaires réseau
 */

import os from 'os';

/**
 * Obtient l'IP locale de la machine
 * @returns {string} Adresse IP locale
 */
export function getLocalIP() {
  const interfaces = os.networkInterfaces();
  
  // Priorité : interfaces réseau actives
  for (const name of Object.keys(interfaces)) {
    for (const iface of interfaces[name]) {
      // IPv4, non interne (pas 127.0.0.1)
      if (iface.family === 'IPv4' && !iface.internal) {
        return iface.address;
      }
    }
  }
  
  return 'localhost';
}

/**
 * Obtient toutes les IPs locales disponibles
 * @returns {Array} Liste des adresses IP
 */
export function getAllLocalIPs() {
  const interfaces = os.networkInterfaces();
  const ips = [];
  
  for (const name of Object.keys(interfaces)) {
    for (const iface of interfaces[name]) {
      if (iface.family === 'IPv4' && !iface.internal) {
        ips.push({
          name,
          address: iface.address,
          netmask: iface.netmask,
        });
      }
    }
  }
  
  return ips;
}

/**
 * Génère une URL complète pour l'accès distant
 * @param {string} ip - Adresse IP
 * @param {number} port - Port
 * @param {string} path - Chemin (optionnel)
 * @param {Object} params - Paramètres query (optionnel)
 * @returns {string} URL complète
 */
export function buildURL(ip, port, path = '', params = {}) {
  let url = `http://${ip}:${port}${path}`;
  
  const queryString = Object.entries(params)
    .map(([key, value]) => `${key}=${encodeURIComponent(value)}`)
    .join('&');
  
  if (queryString) {
    url += `?${queryString}`;
  }
  
  return url;
}