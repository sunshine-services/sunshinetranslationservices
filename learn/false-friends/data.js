/* False friends: English <-> Russian / Ukrainian, and Russian <-> Ukrainian.
   EN pairs: w = the Slavic word, looks = the English look-alike it does NOT mean,
   means = what it does mean (in English), say = how to say the look-alike's real meaning. */
window.STS_FF = {
 en: [
  {w:{ru:'магазин',uk:'магазин'}, looks:'magazine', means:'store, shop', say:{ru:'журнал',uk:'журнал'}, court:false},
  {w:{ru:'аккуратный',uk:'акуратний'}, looks:'accurate', means:'neat, tidy, careful', say:{ru:'точный',uk:'точний'}, court:false},
  {w:{ru:'актуальный',uk:'актуальний'}, looks:'actual', means:'current, relevant, topical', say:{ru:'фактический, действительный',uk:'фактичний, дійсний'}, court:true},
  {w:{ru:'экспертиза',uk:'експертиза'}, looks:'expertise', means:'expert examination; forensic report', say:{ru:'опыт, компетентность',uk:'досвід, фаховість'}, court:true},
  {w:{ru:'характеристика',uk:'характеристика'}, looks:'characteristic', means:'character reference (e.g. from an employer)', say:{ru:'особенность, черта',uk:'особливість, риса'}, court:true},
  {w:{ru:'протокол',uk:'протокол'}, looks:'protocol (etiquette)', means:'official record, written report (e.g. of an interview or hearing)', say:{ru:'этикет, порядок',uk:'етикет, порядок'}, court:true},
  {w:{ru:'фамилия',uk:'прізвище'}, looks:'family', means:'surname, last name', say:{ru:'семья',uk:"сім'я, родина"}, court:true, onlyRu:true},
  {w:{ru:'артист',uk:'артист'}, looks:'artist (painter)', means:'performer, actor', say:{ru:'художник',uk:'художник'}, court:false},
  {w:{ru:'декада',uk:'декада'}, looks:'decade', means:'a ten-day period', say:{ru:'десятилетие',uk:'десятиліття'}, court:false},
  {w:{ru:'интеллигентный',uk:'інтелігентний'}, looks:'intelligent', means:'cultured, well-mannered, educated', say:{ru:'умный',uk:'розумний'}, court:false},
  {w:{ru:'симпатичный',uk:'симпатичний'}, looks:'sympathetic', means:'likeable, good-looking', say:{ru:'сочувствующий, отзывчивый',uk:'співчутливий, чуйний'}, court:false},
  {w:{ru:'кабинет',uk:'кабінет'}, looks:'cabinet (cupboard)', means:'office, study room', say:{ru:'шкаф',uk:'шафа'}, court:false},
  {w:{ru:'патетический',uk:'патетичний'}, looks:'pathetic', means:'high-flown, emotional, solemn', say:{ru:'жалкий',uk:'жалюгідний'}, court:false},
  {w:{ru:'клей',uk:'клей'}, looks:'clay', means:'glue', say:{ru:'глина',uk:'глина'}, court:false},
  {w:{ru:'лунатик',uk:'лунатик'}, looks:'lunatic', means:'sleepwalker', say:{ru:'сумасшедший',uk:'божевільний'}, court:false},
  {w:{ru:'реплика',uk:'репліка'}, looks:'replica', means:'remark, line (in a dialogue)', say:{ru:'копия',uk:'копія'}, court:false},
  {w:{ru:'карьер',uk:"кар'єр"}, looks:'career', means:'quarry (open pit mine)', say:{ru:'карьера',uk:"кар'єра"}, court:false},
  {w:{ru:'проспект',uk:'проспект'}, looks:'prospect', means:'avenue; brochure', say:{ru:'перспектива',uk:'перспектива'}, court:false},
  {w:{ru:'гимназия',uk:'гімназія'}, looks:'gymnasium', means:'academic secondary school', say:{ru:'спортзал',uk:'спортзал'}, court:false},
  {w:{ru:'кондуктор',uk:'кондуктор'}, looks:'conductor (orchestra)', means:'fare collector on a bus or train', say:{ru:'дирижёр',uk:'диригент'}, court:false},
  {w:{ru:'рецепт',uk:'рецепт'}, looks:'receipt', means:'prescription; recipe', say:{ru:'чек, квитанция',uk:'чек, квитанція'}, court:true},
  {w:{ru:'фабрика',uk:'фабрика'}, looks:'fabric', means:'factory', say:{ru:'ткань',uk:'тканина'}, court:false},
  {w:{ru:'бисквит',uk:'бісквіт'}, looks:'biscuit', means:'sponge cake', say:{ru:'печенье',uk:'печиво'}, court:false},
  {w:{ru:'аппликация',uk:'аплікація'}, looks:'application', means:'appliqué (cut-and-paste craft)', say:{ru:'заявление; приложение',uk:'заява; застосунок'}, court:false},
  {w:{ru:'ангина',uk:'ангіна'}, looks:'angina', means:'tonsillitis, strep throat', say:{ru:'стенокардия',uk:'стенокардія'}, court:false}
 ],
 ruuk: [
  /* uk word -> its meaning in Russian (ukRu); ru word -> its meaning in Ukrainian (ruUk) */
  {uk:'краватка', ukRu:'галстук', ru:'кровать', ruUk:'ліжко'},
  {uk:'ліжко', ukRu:'кровать', ru:'ложка', ruUk:'ложка'},
  {uk:'неділя', ukRu:'воскресенье', ru:'неделя', ruUk:'тиждень'},
  {uk:'вродливий', ukRu:'красивый', ru:'уродливый', ruUk:'потворний'},
  {uk:'час', ukRu:'время', ru:'час', ruUk:'година'},
  {uk:'година', ukRu:'час', ru:'година', ruUk:'пора, час (книжн.)'},
  {uk:'питати', ukRu:'спрашивать', ru:'питать', ruUk:'живити, годувати'},
  {uk:'луна', ukRu:'эхо', ru:'луна', ruUk:'місяць'},
  {uk:'мешкати', ukRu:'жить, проживать', ru:'мешкать', ruUk:'баритися, гаятися'},
  {uk:'наглий', ukRu:'внезапный', ru:'наглый', ruUk:'нахабний'},
  {uk:'шар', ukRu:'слой', ru:'шар', ruUk:'куля'},
  {uk:'чоловік', ukRu:'мужчина; муж', ru:'человек', ruUk:'людина'},
  {uk:'орати', ukRu:'пахать', ru:'орать', ruUk:'кричати, горлати'},
  {uk:'злодій', ukRu:'вор', ru:'злодей', ruUk:'лиходій', court:true},
  {uk:'лікувати', ukRu:'лечить', ru:'ликовать', ruUk:'радіти, тріумфувати'},
  {uk:'уважати', ukRu:'считать, полагать', ru:'уважать', ruUk:'поважати'},
  {uk:'лист', ukRu:'письмо', ru:'лист', ruUk:'аркуш; листок', court:true},
  {uk:'дружина', ukRu:'жена', ru:'дружина', ruUk:'загін; військо (іст.)'}
 ]
};
