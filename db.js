const dns = require('dns');
dns.setServers(['8.8.8.8', '8.8.4.4']); // Force Google DNS — fixes ECONNREFUSED on SRV lookups behind restrictive networks

const fs = require('fs');
const path = require('path');
const bcrypt = require('bcryptjs');
const mongoose = require('mongoose');


const LOCAL_DB_PATH = process.env.VERCEL
  ? path.join('/tmp', 'local_storage.json')
  : path.join(__dirname, 'data', 'local_storage.json');

// In-memory / File-backed local store fallback
class LocalStore {
  constructor() {
    this.data = {
      users: [],
      alertLogs: []
    };
    this.load();
  }

  load() {
    try {
      if (fs.existsSync(LOCAL_DB_PATH)) {
        const raw = fs.readFileSync(LOCAL_DB_PATH, 'utf-8');
        this.data = JSON.parse(raw);
      } else {
        const seedPath = path.join(__dirname, 'data', 'local_storage.json');
        if (fs.existsSync(seedPath)) {
          const raw = fs.readFileSync(seedPath, 'utf-8');
          this.data = JSON.parse(raw);
          this.save();
        } else {
          this.save();
        }
      }
    } catch (err) {
      console.warn('Could not read local_storage.json, using in-memory fallback:', err.message);
    }
  }

  save() {
    try {
      const dir = path.dirname(LOCAL_DB_PATH);
      if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
      fs.writeFileSync(LOCAL_DB_PATH, JSON.stringify(this.data, null, 2), 'utf-8');
    } catch (err) {
      console.warn('Local file write skipped (using in-memory):', err.message);
    }
  }

  findUserByEmail(email) {
    return this.data.users.find(u => u.email.toLowerCase() === email.toLowerCase());
  }

  findUserById(id) {
    return this.data.users.find(u => u.id === id);
  }

  createUser(userObj) {
    this.data.users.push(userObj);
    this.save();
    return userObj;
  }

  updateUser(id, updates) {
    const user = this.findUserById(id);
    if (!user) return null;
    Object.assign(user, updates);
    this.save();
    return user;
  }

  getSubscribersForStation(stationName) {
    return this.data.users.filter(u => {
      if (!u.emailAlertsEnabled) return false;
      if (u.role === 'authority') return true; // Authority gets all critical alerts
      return u.monitoredStation && u.monitoredStation.toLowerCase() === stationName.toLowerCase();
    });
  }

  addAlertLog(logObj) {
    this.data.alertLogs.unshift(logObj);
    if (this.data.alertLogs.length > 200) {
      this.data.alertLogs = this.data.alertLogs.slice(0, 200);
    }
    this.save();
    return logObj;
  }

  getAlertLogs(limit = 50) {
    return this.data.alertLogs.slice(0, limit);
  }
}

const localStore = new LocalStore();
let isMongoConnected = false;

// Mongoose Schemas (used when MongoDB URI is supplied)
const userSchema = new mongoose.Schema({
  name: { type: String, required: true },
  email: { type: String, required: true, unique: true, lowercase: true },
  passwordHash: { type: String, required: true },
  role: { type: String, enum: ['citizen', 'authority'], default: 'citizen' },
  monitoredStation: { type: String, default: 'Taliye (Mahad)' },
  emailAlertsEnabled: { type: Boolean, default: true },
  createdAt: { type: Date, default: Date.now }
});

const alertLogSchema = new mongoose.Schema({
  stationId: String,
  stationName: { type: String, required: true },
  region: { type: String, default: 'Maharashtra' },
  state: String,
  district: { type: String, default: '' },
  riskScore: { type: Number, required: true },
  riskLevel: { type: String, required: true },
  triggerSource: { type: String, default: 'automated' },
  recipients: [String],
  status: { type: String, default: 'Email Sent' },
  details: mongoose.Schema.Types.Mixed,
  sentAt: { type: Date, default: Date.now }
});

const hazardReportSchema = new mongoose.Schema({
  type:        { type: String, required: true },   // crack, slope, rock, road, seepage, landslide, other
  description: { type: String, default: '' },
  latitude:    { type: Number, default: null },
  longitude:   { type: Number, default: null },
  station:     { type: String, default: 'Unknown' },
  region:      { type: String, default: 'Maharashtra' },
  district:    { type: String, default: '' },
  state:       { type: String, default: 'Maharashtra' },
  reportedBy:  { type: String, default: 'anonymous' },  // user email or 'anonymous'
  status:      { type: String, enum: ['pending', 'verified', 'dismissed'], default: 'pending' },
  submittedAt: { type: Date, default: Date.now }
});

let UserModel;
let AlertLogModel;
let HazardReportModel;

async function initDB() {
  const mongoUri = process.env.MONGODB_URI;
  if (mongoUri && mongoUri.trim().length > 0) {
    try {
      await mongoose.connect(mongoUri, { serverSelectionTimeoutMS: 5000 });
      isMongoConnected = true;
      UserModel         = mongoose.model('User', userSchema);
      AlertLogModel     = mongoose.model('AlertLog', alertLogSchema);
      HazardReportModel = mongoose.model('HazardReport', hazardReportSchema);
      console.log('✅ Connected to MongoDB via Mongoose.');
    } catch (err) {
      console.warn('⚠️ MongoDB connection failed:', err.message);
      console.log('ℹ️ Falling back gracefully to Local Storage.');
      isMongoConnected = false;
    }
  } else {
    console.log('ℹ️ No MONGODB_URI provided in .env — using Local Embedded Storage.');
  }

  // Ensure default seed accounts exist in store
  await seedDefaultAccounts();
}

async function seedDefaultAccounts() {
  const defaultAuthEmail = (process.env.DEFAULT_AUTHORITY_EMAIL || 'authority@raksha360.gov.in').toLowerCase();
  const defaultAuthPass = process.env.DEFAULT_AUTHORITY_PASS || 'Admin@123';
  const defaultCitizenEmail = (process.env.ALERT_TEST_RECIPIENT || 'citizen@raksha360.gov.in').toLowerCase();
  const salt = bcrypt.genSaltSync(10);
  const hash = bcrypt.hashSync(defaultAuthPass, salt);

  if (isMongoConnected && UserModel) {
    const existingAuth = await UserModel.findOne({ email: defaultAuthEmail });
    if (!existingAuth) {
      await UserModel.create({
        name: 'State Disaster Management Authority (Maharashtra & NER)',
        email: defaultAuthEmail,
        passwordHash: hash,
        role: 'authority',
        monitoredStation: 'ALL',
        emailAlertsEnabled: true
      });
      console.log('🌱 Seeded default Authority account in MongoDB:', defaultAuthEmail);
    }

    const existingCitizen = await UserModel.findOne({ email: defaultCitizenEmail });
    if (!existingCitizen) {
      await UserModel.create({
        name: 'Demo Citizen',
        email: defaultCitizenEmail,
        passwordHash: hash,
        role: 'citizen',
        monitoredStation: 'Taliye (Mahad)',
        emailAlertsEnabled: true
      });
      console.log('🌱 Seeded default Citizen account in MongoDB:', defaultCitizenEmail);
    }
  } else {
    const existingAuth = localStore.findUserByEmail(defaultAuthEmail);
    if (!existingAuth) {
      localStore.createUser({
        id: 'auth_seed_' + Date.now(),
        name: 'State Disaster Management Authority (Maharashtra & NER)',
        email: defaultAuthEmail,
        passwordHash: hash,
        role: 'authority',
        monitoredStation: 'ALL',
        emailAlertsEnabled: true,
        createdAt: new Date().toISOString()
      });
      console.log('🌱 Seeded default Authority account in Local Storage:', defaultAuthEmail);
    }

    const existingCitizen = localStore.findUserByEmail(defaultCitizenEmail);
    if (!existingCitizen) {
      localStore.createUser({
        id: 'usr_seed_' + Date.now(),
        name: 'Demo Citizen',
        email: defaultCitizenEmail,
        passwordHash: hash,
        role: 'citizen',
        monitoredStation: 'Taliye (Mahad)',
        emailAlertsEnabled: true,
        createdAt: new Date().toISOString()
      });
      console.log('🌱 Seeded default Citizen account in Local Storage:', defaultCitizenEmail);
    }
  }
}

// Unified Database Access Layer
const DB = {
  isMongo: () => isMongoConnected,

  async findUserByEmail(email) {
    if (isMongoConnected && UserModel) {
      const user = await UserModel.findOne({ email: email.toLowerCase() });
      if (!user) return null;
      return {
        id: user._id.toString(),
        name: user.name,
        email: user.email,
        passwordHash: user.passwordHash,
        role: user.role,
        monitoredStation: user.monitoredStation,
        emailAlertsEnabled: user.emailAlertsEnabled,
        createdAt: user.createdAt
      };
    }
    return localStore.findUserByEmail(email);
  },

  async findUserById(id) {
    if (isMongoConnected && UserModel) {
      const user = await UserModel.findById(id);
      if (!user) return null;
      return {
        id: user._id.toString(),
        name: user.name,
        email: user.email,
        role: user.role,
        monitoredStation: user.monitoredStation,
        emailAlertsEnabled: user.emailAlertsEnabled,
        createdAt: user.createdAt
      };
    }
    const user = localStore.findUserById(id);
    if (!user) return null;
    return {
      id: user.id,
      name: user.name,
      email: user.email,
      role: user.role,
      monitoredStation: user.monitoredStation,
      emailAlertsEnabled: user.emailAlertsEnabled,
      createdAt: user.createdAt
    };
  },

  async createUser({ name, email, password, role = 'citizen', monitoredStation = 'Taliye (Mahad)', emailAlertsEnabled = true }) {
    const salt = bcrypt.genSaltSync(10);
    const passwordHash = bcrypt.hashSync(password, salt);

    if (isMongoConnected && UserModel) {
      const doc = await UserModel.create({
        name,
        email: email.toLowerCase(),
        passwordHash,
        role,
        monitoredStation,
        emailAlertsEnabled
      });
      return {
        id: doc._id.toString(),
        name: doc.name,
        email: doc.email,
        role: doc.role,
        monitoredStation: doc.monitoredStation,
        emailAlertsEnabled: doc.emailAlertsEnabled
      };
    }

    const newUser = {
      id: 'usr_' + Date.now() + '_' + Math.random().toString(36).substring(2, 7),
      name,
      email: email.toLowerCase(),
      passwordHash,
      role,
      monitoredStation,
      emailAlertsEnabled,
      createdAt: new Date().toISOString()
    };
    localStore.createUser(newUser);
    return {
      id: newUser.id,
      name: newUser.name,
      email: newUser.email,
      role: newUser.role,
      monitoredStation: newUser.monitoredStation,
      emailAlertsEnabled: newUser.emailAlertsEnabled
    };
  },

  async updateUserPreferences(id, { monitoredStation, emailAlertsEnabled }) {
    if (isMongoConnected && UserModel) {
      const updates = {};
      if (monitoredStation !== undefined) updates.monitoredStation = monitoredStation;
      if (emailAlertsEnabled !== undefined) updates.emailAlertsEnabled = emailAlertsEnabled;
      const doc = await UserModel.findByIdAndUpdate(id, updates, { new: true });
      if (!doc) return null;
      return {
        id: doc._id.toString(),
        name: doc.name,
        email: doc.email,
        role: doc.role,
        monitoredStation: doc.monitoredStation,
        emailAlertsEnabled: doc.emailAlertsEnabled
      };
    }

    return localStore.updateUser(id, {
      ...(monitoredStation !== undefined ? { monitoredStation } : {}),
      ...(emailAlertsEnabled !== undefined ? { emailAlertsEnabled } : {})
    });
  },

  async getSubscribersForStation(stationName) {
    if (isMongoConnected && UserModel) {
      const list = await UserModel.find({
        emailAlertsEnabled: true,
        $or: [
          { role: 'authority' },
          { monitoredStation: new RegExp('^' + stationName.trim() + '$', 'i') }
        ]
      });
      return list.map(u => ({
        id: u._id.toString(),
        name: u.name,
        email: u.email,
        role: u.role,
        monitoredStation: u.monitoredStation
      }));
    }
    return localStore.getSubscribersForStation(stationName);
  },

  async recordAlert({ stationId, stationName, region, state, district = '', riskScore, riskLevel, triggerSource, recipients, status = 'Email Sent', details = {} }) {
    const resolvedRegion = region || (state === 'Maharashtra' ? 'Maharashtra' : 'NER');
    if (isMongoConnected && AlertLogModel) {
      const doc = await AlertLogModel.create({
        stationId,
        stationName,
        region: resolvedRegion,
        state,
        district,
        riskScore,
        riskLevel,
        triggerSource,
        recipients,
        status,
        details,
        sentAt: new Date()
      });
      return {
        id: doc._id.toString(),
        stationName: doc.stationName,
        region: doc.region,
        state: doc.state,
        district: doc.district,
        riskScore: doc.riskScore,
        riskLevel: doc.riskLevel,
        triggerSource: doc.triggerSource,
        recipients: doc.recipients,
        status: doc.status,
        sentAt: doc.sentAt
      };
    }

    const log = {
      id: 'alert_' + Date.now() + '_' + Math.random().toString(36).substring(2, 6),
      stationId,
      stationName,
      region: resolvedRegion,
      state,
      district,
      riskScore,
      riskLevel,
      triggerSource,
      recipients,
      status,
      details,
      sentAt: new Date().toISOString()
    };
    return localStore.addAlertLog(log);
  },

  async getAlertHistory(limit = 50, filters = {}) {
    const { region, state, district } = filters || {};
    if (isMongoConnected && AlertLogModel) {
      const q = {};
      if (region && region !== 'ALL') q.region = new RegExp('^' + region.trim() + '$', 'i');
      if (state && state !== 'ALL') q.state = new RegExp('^' + state.trim() + '$', 'i');
      if (district && district !== 'ALL') q.district = new RegExp('^' + district.trim() + '$', 'i');
      const list = await AlertLogModel.find(q).sort({ sentAt: -1 }).limit(limit);
      return list.map(l => ({
        id: l._id.toString(),
        stationName: l.stationName,
        region: l.region || (l.state === 'Maharashtra' ? 'Maharashtra' : 'NER'),
        state: l.state,
        district: l.district || '',
        riskScore: l.riskScore,
        riskLevel: l.riskLevel,
        triggerSource: l.triggerSource,
        recipients: l.recipients,
        status: l.status,
        sentAt: l.sentAt
      }));
    }
    let logs = localStore.getAlertLogs(200).map(l => ({
      ...l,
      region: l.region || (l.state === 'Maharashtra' ? 'Maharashtra' : 'NER')
    }));
    if (region && region !== 'ALL') logs = logs.filter(l => (l.region || '').toLowerCase() === region.trim().toLowerCase());
    if (state && state !== 'ALL') logs = logs.filter(l => (l.state || '').toLowerCase() === state.trim().toLowerCase());
    if (district && district !== 'ALL') logs = logs.filter(l => (l.district || '').toLowerCase() === district.trim().toLowerCase());
    return logs.slice(0, limit);
  },

  // ── Hazard Reports ─────────────────────────────────────────────
  async recordHazardReport({ type, description, latitude, longitude, station, region, district = '', state, reportedBy = 'anonymous' }) {
    const resolvedRegion = region || (state === 'Maharashtra' ? 'Maharashtra' : 'NER');
    if (isMongoConnected && HazardReportModel) {
      const doc = await HazardReportModel.create({
        type, description, latitude, longitude, station, region: resolvedRegion, district, state, reportedBy
      });
      return {
        id: doc._id.toString(),
        type: doc.type,
        description: doc.description,
        latitude: doc.latitude,
        longitude: doc.longitude,
        station: doc.station,
        region: doc.region,
        district: doc.district,
        state: doc.state,
        reportedBy: doc.reportedBy,
        status: doc.status,
        submittedAt: doc.submittedAt
      };
    }
    // Local fallback
    const report = {
      id: 'RPT-' + Date.now() + '-' + Math.random().toString(36).substring(2, 6),
      type, description, latitude, longitude, station, region: resolvedRegion, district, state, reportedBy,
      status: 'pending',
      submittedAt: new Date().toISOString()
    };
    if (!localStore.data.hazardReports) localStore.data.hazardReports = [];
    localStore.data.hazardReports.unshift(report);
    if (localStore.data.hazardReports.length > 500) localStore.data.hazardReports = localStore.data.hazardReports.slice(0, 500);
    localStore.save();
    return report;
  },

  async getHazardReports(limit = 100, filters = {}) {
    const { region, state, district } = filters || {};
    if (isMongoConnected && HazardReportModel) {
      const q = {};
      if (region && region !== 'ALL') q.region = new RegExp('^' + region.trim() + '$', 'i');
      if (state && state !== 'ALL') q.state = new RegExp('^' + state.trim() + '$', 'i');
      if (district && district !== 'ALL') q.district = new RegExp('^' + district.trim() + '$', 'i');
      const list = await HazardReportModel.find(q).sort({ submittedAt: -1 }).limit(limit);
      return list.map(r => ({
        id: r._id.toString(),
        type: r.type,
        description: r.description,
        latitude: r.latitude,
        longitude: r.longitude,
        station: r.station,
        region: r.region || (r.state === 'Maharashtra' ? 'Maharashtra' : 'NER'),
        district: r.district || '',
        state: r.state,
        reportedBy: r.reportedBy,
        status: r.status,
        submittedAt: r.submittedAt
      }));
    }
    let reports = (localStore.data.hazardReports || []).map(r => ({
      ...r,
      region: r.region || (r.state === 'Maharashtra' ? 'Maharashtra' : 'NER')
    }));
    if (region && region !== 'ALL') reports = reports.filter(r => (r.region || '').toLowerCase() === region.trim().toLowerCase());
    if (state && state !== 'ALL') reports = reports.filter(r => (r.state || '').toLowerCase() === state.trim().toLowerCase());
    if (district && district !== 'ALL') reports = reports.filter(r => (r.district || '').toLowerCase() === district.trim().toLowerCase());
    return reports.slice(0, limit);
  }
};

module.exports = {
  initDB,
  DB
};
