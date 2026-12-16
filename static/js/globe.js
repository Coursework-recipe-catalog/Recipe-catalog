// Страница «Кухни мира»: глобус, флажки и карточка выбранной кухни

// 1. Берём данные, которые положил в страницу Django (json_script)
const cuisines = JSON.parse(document.getElementById('cuisines-data').textContent);
const catalogUrl = document.getElementById('catalog-url').value;
const recipeUrlTemplate = document.getElementById('recipe-url-template').value;
const mapUrl = document.getElementById('map-url').value;

let selected = null;  // сейчас выбранная кухня (или null)

// 2. Элементы страницы
const card = document.getElementById('cuisine-card');
const cardFlag = document.getElementById('card-flag');
const cardTitle = document.getElementById('card-title');
const cardCount = document.getElementById('card-count');
const cardRecipes = document.getElementById('card-recipes');
const cardLink = document.getElementById('card-link');
const chips = document.querySelectorAll('.cuisine-chip');

// 3. Ищем кухню по номеру страны на карте (map_id)
function findByMapId(mapId) {
  for (let i = 0; i < cuisines.length; i++) {
    if (cuisines[i].map_id === String(mapId)) {
      return cuisines[i];
    }
  }
  return null;
}

// 4. Показываем карточку выбранной кухни
function showCard(cuisine) {
  cardFlag.className = 'flag flag-md flag-country-' + cuisine.code;
  cardTitle.textContent = cuisine.name;
  cardCount.textContent = 'Рецептов: ' + cuisine.count;
  cardLink.href = catalogUrl + '?cuisine=' + cuisine.id;

  cardRecipes.innerHTML = '';
  for (let i = 0; i < cuisine.top.length; i++) {
    const recipe = cuisine.top[i];
    const link = document.createElement('a');
    link.href = recipeUrlTemplate.replace('/0/', '/' + recipe.id + '/');
    link.className = 'd-block mb-1';
    link.textContent = recipe.title + '  ' + recipe.stars;
    cardRecipes.appendChild(link);
  }
  card.classList.remove('d-none');
}

// 5. Выбор кухни (с глобуса или из кнопки-чипа)
function selectCuisine(cuisine) {
  selected = cuisine;
  showCard(cuisine);

  // подсвечиваем нужный чип
  for (let i = 0; i < chips.length; i++) {
    if (chips[i].dataset.id === String(cuisine.id)) {
      chips[i].classList.add('active');
    } else {
      chips[i].classList.remove('active');
    }
  }

  // перерисовываем страны и флажки, поворачиваем глобус к стране
  globe.polygonsData(globe.polygonsData());
  globe.htmlElementsData(cuisines);
  globe.pointOfView({ lat: cuisine.lat, lng: cuisine.lng, altitude: 1.8 }, 1000);
}

// 6. Цвет страны: выбранная — тёмная, кухни из каталога — оранжевые, остальные — светлые
function countryColor(feature) {
  const cuisine = findByMapId(feature.id);
  if (cuisine === null) {
    return '#f3e3c8';
  }
  if (selected !== null && selected.id === cuisine.id) {
    return '#b3380f';
  }
  return '#e8863a';
}

// 7. Флажок-значок на глобусе
function makePin(cuisine) {
  const pin = document.createElement('div');
  pin.className = 'globe-pin';
  if (selected !== null && selected.id === cuisine.id) {
    pin.classList.add('active');
  }
  pin.innerHTML = '<span class="flag flag-country-' + cuisine.code + '"></span>';
  pin.title = cuisine.name;
  pin.onclick = function () {
    selectCuisine(cuisine);
  };
  return pin;
}

// 8. Создаём глобус
const globeBox = document.getElementById('globe');

const globe = Globe()(globeBox)
  .width(globeBox.clientWidth)
  .height(620)
  .backgroundColor('rgba(0,0,0,0)')
  .showAtmosphere(true)
  .atmosphereColor('#f0a868')
  .polygonAltitude(0.01)
  .polygonCapColor(countryColor)
  .polygonSideColor(function () { return '#d9a56a'; })
  .polygonStrokeColor(function () { return '#fffaf0'; })
  .polygonLabel(function (feature) {
    const cuisine = findByMapId(feature.id);
    return cuisine === null ? '' : cuisine.name;
  })
  .onPolygonClick(function (feature) {
    const cuisine = findByMapId(feature.id);
    if (cuisine !== null) {
      selectCuisine(cuisine);
    }
  })
  .htmlElementsData(cuisines)
  .htmlLat('lat')
  .htmlLng('lng')
  .htmlElement(makePin);

// цвет «моря» — тёплый, песочный
globe.globeMaterial().color.set('#f7d9a8');

// медленное вращение, пока ничего не выбрано
globe.controls().autoRotate = true;
globe.controls().autoRotateSpeed = 0.5;
globe.pointOfView({ lat: 35, lng: 20, altitude: 2.4 });

// 9. Загружаем контуры стран и передаём глобусу
fetch(mapUrl)
  .then(function (response) { return response.json(); })
  .then(function (world) {
    const countries = topojson.feature(world, world.objects.countries).features;
    globe.polygonsData(countries);
  });

// 10. Нажатия на чипы под текстом
for (let i = 0; i < chips.length; i++) {
  chips[i].onclick = function () {
    for (let j = 0; j < cuisines.length; j++) {
      if (String(cuisines[j].id) === chips[i].dataset.id) {
        globe.controls().autoRotate = false;
        selectCuisine(cuisines[j]);
      }
    }
  };
}

// при любом нажатии на глобус вращение останавливаем
globeBox.addEventListener('mousedown', function () {
  globe.controls().autoRotate = false;
});

// подгоняем ширину при изменении окна
window.addEventListener('resize', function () {
  globe.width(globeBox.clientWidth);
});