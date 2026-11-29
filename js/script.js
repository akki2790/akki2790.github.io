(function ($) {

  "use strict";

  // ------------------------------------------------------------------------------ //
  // Overlay Menu Navigation
  // ------------------------------------------------------------------------------ //
  var overlayMenu = function () {

    if (!$('.nav-overlay').length) {
      return false;
    }

    var body = undefined;
    var menu = undefined;
    var menuItems = undefined;
    var init = function init() {
      body = document.querySelector('body');
      menu = document.querySelector('.menu-btn');
      menuItems = document.querySelectorAll('.nav__list-item');
      applyListeners();
    };
    var applyListeners = function applyListeners() {
      menu.addEventListener('click', function () {
        return toggleClass(body, 'nav-active');
      });
    };
    var toggleClass = function toggleClass(element, stringClass) {
      if (element.classList.contains(stringClass)) element.classList.remove(stringClass); else element.classList.add(stringClass);
    };
    init();
  }


  // Portfolio Slider
  var swiper = new Swiper(".portfolio-Swiper", {
    slidesPerView: 4,
    spaceBetween: 30,
    pagination: {
      el: ".swiper-pagination",
      clickable: true,
    },
    // Prev/next arrow buttons
    navigation: {
      nextEl: ".portfolio-Swiper .swiper-button-next",
      prevEl: ".portfolio-Swiper .swiper-button-prev",
    },
    // Two-finger horizontal trackpad scroll (vertical scroll still scrolls the page)
    mousewheel: {
      forceToAxis: true,
    },
    keyboard: {
      enabled: true,
      onlyInViewport: true,
    },
    grabCursor: true,
    breakpoints: {
      300: {
        slidesPerView: 2,
      },
      768: {
        slidesPerView: 2,
        spaceBetween: 20,
      },
      1200: {
        slidesPerView: 3,
        spaceBetween: 30,
      },
    },
  });

  // Animate Texts
  var initTextFx = function () {
    $('.txt-fx').each(function () {
      var newstr = '';
      var count = 0;
      var delay = 100;
      var stagger = 10;
      var words = this.textContent.split(/\s/);
      var arrWords = new Array();
      
      $.each( words, function( key, value ) {
        newstr = '<span class="word">';

        for ( var i = 0, l = value.length; i < l; i++ ) {
          newstr += "<span class='letter' style='transition-delay:"+ ( delay + stagger * count ) +"ms;'>"+ value[ i ] +"</span>";
          count++;
        }
        newstr += '</span>';

        arrWords.push(newstr);
        count++;
      });

      this.innerHTML = arrWords.join("<span class='letter' style='transition-delay:"+ delay +"ms;'>&nbsp;</span>");
    });
  }

  // init Isotope
  var initIsotope = function() {
    
    $('.grid').each(function(){

      // $('.grid').imagesLoaded( function() {
        // images have loaded
        var $buttonGroup = $( '.button-group' );
        var $checked = $buttonGroup.find('.is-checked');
        var filterValue = $checked.attr('data-filter');
  
        var $grid = $('.grid').isotope({
          itemSelector: '.portfolio-item',
          // layoutMode: 'fitRows',
          filter: filterValue
        });
    
        // bind filter button click
        $('.button-group').on( 'click', 'a', function(e) {
          e.preventDefault();
          filterValue = $( this ).attr('data-filter');
          $grid.isotope({ filter: filterValue });
        });
    
        // change is-checked class on buttons
        $('.button-group').each( function( i, buttonGroup ) {
          $buttonGroup.on( 'click', 'a', function() {
            $buttonGroup.find('.is-checked').removeClass('is-checked');
            $( this ).addClass('is-checked');
          });
        });
      // });

    });
  }

  // init Chocolat light box
  var initChocolat = function() {
    Chocolat(document.querySelectorAll('.image-link'), {
      imageSize: 'contain',
      loop: true,
    })
  }

  $(document).ready(function () {

    overlayMenu();
    initTextFx();
    initChocolat();

    // Articles menu item: clicking it follows its link to the article cards
    // (on the home page) AND opens the list of articles underneath it.
    var articlesToggle = document.getElementById('articles-toggle');
    var articlesList = document.getElementById('articles-collapse');
    if (articlesToggle && articlesList && window.bootstrap) {
      var articlesCollapse = bootstrap.Collapse.getOrCreateInstance(articlesList, { toggle: false });
      articlesList.addEventListener('show.bs.collapse', function () {
        articlesToggle.classList.remove('collapsed');
        articlesToggle.setAttribute('aria-expanded', 'true');
      });
      articlesList.addEventListener('hide.bs.collapse', function () {
        articlesToggle.classList.add('collapsed');
        articlesToggle.setAttribute('aria-expanded', 'false');
      });
      articlesToggle.addEventListener('click', function () {
        articlesCollapse.show();   // the link itself still navigates to #articles
      });
      // Clicking any other menu item (Home, Biodata, ...) or any article in the
      // list closes the list.
      document.querySelectorAll('#one-page-menu a').forEach(function (link) {
        if (link !== articlesToggle) {
          link.addEventListener('click', function () {
            articlesCollapse.hide();
          });
        }
      });
      // Coming back with the browser's Back button can restore the page exactly
      // as it was left, list still open; close it in that case.
      window.addEventListener('pageshow', function (e) {
        if (e.persisted) {
          articlesCollapse.hide();
        }
      });
      // Arriving from another page via index.html#articles: open the list too.
      if (window.location.hash === '#articles') {
        articlesCollapse.show();
      }
    }

    // mobile menu
    $('.menu-btn').click(function(e){
      e.preventDefault();
      $('body').toggleClass('nav-active');
    });

    AOS.init({
      duration: 1200,
      // once: true,
    })

    // AOS measures element positions once at init. On a first (uncached) visit,
    // images and iframes load afterwards and push content down, leaving AOS with
    // stale trigger points (bottom of the page stays blank). Re-measure as each
    // one finishes loading.
    $('img, iframe').on('load', function () {
      AOS.refresh();
    });

  });


  // window load
  $(window).load(function () {
    $(".preloader").fadeOut("slow");
    initIsotope();
    // Everything has loaded, so the layout is final: re-measure AOS positions.
    AOS.refresh();
  })


})(jQuery);