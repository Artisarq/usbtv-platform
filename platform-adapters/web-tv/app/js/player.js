/* ReSmart - capa de reproduccion con tres motores. NINGUNO de los dos primeros se ha ejecutado en un TV real.
   1. Samsung Tizen: webapis.avplay (API oficial del TV).
   2. Samsung Orsay 2010-2014: plugin <object classid="clsid:SAMSUNG-INFOLINK-PLAYER">. Uso tomado de codigo publico:
      Play(url) con sufijo '|COMPONENT=HLS' para HLS, Stop(), SetDisplayArea(x,y,w,h) y eventos asignados como
      nombre de funcion global en texto (p.ej. plugin.OnBufferingComplete = 'Nombre.funcion').
      Fuentes: github.com/piecioshka/slides-first-app-on-samsung-smart-tv (apps/3-app-with-player) y
      github.com/nkatchik/smarttv-twitch (src/platforms/orsay/player.js).
   3. Resto (LG webOS/NetCast, laboratorio): <video> HTML5. */
var RSPlayer = (function () {
  var video = null, listener = null, mode = 'html5', orsay = null, orsayTime = 0;
  function hasAV() { try { return !!(window.webapis && webapis.avplay); } catch (e) { return false; } }
  function hasOrsay() {
    var p = document.getElementById('pluginPlayer');
    try { return !!(p && typeof p.Play !== 'undefined' && window.Common && Common.API); } catch (e) { return false; }
  }
  var ev = { // llamados por el plugin Orsay por nombre
    onRendering: function () { listener.onPlaying(); },
    onTime: function (ms) { orsayTime = (parseInt(ms, 10) || 0) / 1000; },
    onError: function (what) { return function () { listener.onError('orsay_' + what); }; }
  };
  function init(videoEl, l) {
    video = videoEl; listener = l;
    mode = hasAV() ? 'avplay' : (hasOrsay() ? 'orsay' : 'html5');
    if (mode === 'orsay') {
      orsay = document.getElementById('pluginPlayer');
      ev.connFail = ev.onError('connection_failed'); ev.notFound = ev.onError('stream_not_found');
      ev.netDisc = ev.onError('network_disconnected'); ev.renderErr = ev.onError('render_error');
      ev.authFail = ev.onError('authentication_failed');
      orsay.OnRenderingComplete = 'RSPlayer._ev.onRendering';
      orsay.OnBufferingComplete = 'RSPlayer._ev.onRendering';
      orsay.OnCurrentPlayTime = 'RSPlayer._ev.onTime';
      orsay.OnConnectionFailed = 'RSPlayer._ev.connFail';
      orsay.OnStreamNotFound = 'RSPlayer._ev.notFound';
      orsay.OnNetworkDisconnected = 'RSPlayer._ev.netDisc';
      orsay.OnRenderError = 'RSPlayer._ev.renderErr';
      orsay.OnAuthenticationFailed = 'RSPlayer._ev.authFail';
      try { orsay.SetDisplayArea(0, 0, 960, 540); } catch (e) {}
    } else if (mode === 'html5') {
      video.addEventListener('playing', function () { listener.onPlaying(); });
      video.addEventListener('error', function () { listener.onError('video_error_' + (video.error ? video.error.code : '?')); });
      video.addEventListener('stalled', function () { listener.onStall(); });
      video.addEventListener('ended', function () { listener.onError('fin_inesperado'); });
    }
  }
  function play(url) {
    stop();
    if (mode === 'avplay') {
      try {
        webapis.avplay.open(url);
        webapis.avplay.setDisplayRect(0, 0, 1920, 1080);
        webapis.avplay.setListener({
          onbufferingcomplete: function () {},
          onstreamcompleted: function () { listener.onError('fin_inesperado'); },
          onerror: function (e) { listener.onError('avplay_' + e); },
          onevent: function () {}
        });
        webapis.avplay.prepareAsync(function () { webapis.avplay.play(); listener.onPlaying(); },
                                    function (e) { listener.onError('avplay_prepare_' + e); });
      } catch (e) { listener.onError('avplay_excepcion_' + e); }
    } else if (mode === 'orsay') {
      orsayTime = 0;
      var u = /\.m3u8(\?|$)/i.test(url) ? url + '|COMPONENT=HLS' : url;
      try { orsay.Play(u); } catch (e) { listener.onError('orsay_excepcion_' + e); }
    } else {
      video.src = url;
      var p = video.play();
      if (p && p.catch) p.catch(function (e) { listener.onError('play_rechazado_' + (e && e.name)); });
    }
  }
  function stop() {
    if (mode === 'avplay') { try { webapis.avplay.stop(); webapis.avplay.close(); } catch (e) {} }
    else if (mode === 'orsay') { try { orsay.Stop(); } catch (e) {} }
    else if (video) { video.pause(); video.removeAttribute('src'); try { video.load(); } catch (e) {} }
  }
  function position() {
    try {
      if (mode === 'avplay') return webapis.avplay.getCurrentTime() / 1000;
      if (mode === 'orsay') return orsayTime;
      return video.currentTime;
    } catch (e) { return 0; }
  }
  return { init: init, play: play, stop: stop, position: position, _ev: ev,
           mode: function () { return mode; }, usingAVPlay: function () { return mode === 'avplay'; } };
})();
