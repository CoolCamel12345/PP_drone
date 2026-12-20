function app = pp_drone_sim(varargin)
%PP_DRONE_SIM Interactive flight-test simulator (Pilot mode + Scenario mode).
%   pp_drone_sim            launch the mission-control interface
%   app = pp_drone_sim('Visible','off')   build without showing (self-test)
%
% One window: virtual RC transmitter (left), live 3D flight display (centre),
% telemetry table (right), control-system monitoring plots (bottom).
% Both modes step the SAME physics/propulsion/controller path, ppdr.sim_step:
%   pilot sticks -> ppdr.pilot_mapping -> ppdr.controller_step (cascaded PID +
%   mixer) -> ppdr.propulsion (command -> RPM lag -> thrust) -> ppdr.rigid_body_rhs.
% Sticks only create controller REFERENCES. TRUE = ideal simulation state;
% MEAS = modelled sensor output (identical unless the placeholder noise model is on).
% Simulation only: plant values are assumptions; propulsion is the 4S/1606 reference
% table, not the 3S/1404 candidate. Nothing here is evidence about the aircraft.
%
% Keys: W/S throttle, A/D yaw, Arrows pitch/roll, Space centre sticks,
%       Enter start/pause, R reset, Z arm/disarm.
ip = inputParser; addParameter(ip,'Visible','on'); addParameter(ip,'Spawn','ground');
parse(ip,varargin{:});
here = fileparts(mfilename('fullpath')); addpath(genpath(here));
C = palette();
cfgBase = ppdr.default_config();
scNames = {'hover','motor_step','roll_disturbance','pitch_disturbance','yaw_command','altitude_disturbance','combined_step'};
scDur   = [30 3 10 10 10 10 10];
SIGNAL = 25; sampleDt = 1/SIGNAL; WIN_S = 20; NB = WIN_S*SIGNAL;   % plot buffer

% ------------------------------------------------------------ state
S = struct('status','READY','running',false,'mode','PILOT','armed',false,'speed',1, ...
    'pad',struct('thr',0,'yaw',0,'roll',0,'pitch',0),'drag',0, ...
    'keys',struct('thr',0,'yaw',0,'roll',0,'pitch',0),'keyv',struct('thr',0,'yaw',0,'roll',0,'pitch',0), ...
    'thr_manual',0,'flight_mode','velocity','throttle_mode','altitude','acc',0, ...
    'tick',0,'nsample',0,'sampleCounter',0,'msg','','camMode','FOLLOW','yawUnw',[0 0],'trail',nan(3,600),'ntrail',0, ...
    'hist',zeros(0,40),'nhist',0,'pidAxis',1,'noiseOn',false);
S.cfg = cfgBase; S.sim = []; S.timer = []; S.clock = tic; S.B = []; S.last = []; S.tNum = tic; S.tPlot = tic;
fig = []; H = struct();
buildUI(); resetSim(); updateAll(true);
if strcmp(ip.Results.Visible,'on'), fig.Visible = 'on'; end
S.timer = timer('ExecutionMode','fixedSpacing','Period',0.04,'BusyMode','drop','TimerFcn',@(~,~)tickFcn(),'Name','pp_drone_sim');
start(S.timer);
app.fig = fig; app.tick = @tickFcn; app.getState = @getState; app.setSticks = @setSticks;
app.start = @() setRunning(true); app.pause = @() setRunning(false); app.reset = @resetSim;
app.arm = @(v) setArm(v); app.setMode = @(m) setModeStr(m); app.setFlightMode = @(m) setFlightMode(m);
app.setThrottleMode = @(m) setThrottleMode(m); app.exportPNG = @(f) exportapp(fig,f);
app.close = @closeApp; app.setSensorNoise = @(v) setNoise(v); app.runScenario = @runScenarioNamed;
app.advance = @advanceSteps; app.saveLog = @saveLog;

% ============================================================ BUILD UI
    function buildUI()
        fig = uifigure('Name','PP DRONE  |  FLIGHT TEST SIMULATOR','Color',C.bg,'Position',[40 40 1680 980],'Visible','off');
        fig.CloseRequestFcn = @(~,~)closeApp();
        fig.WindowKeyPressFcn = @(~,e)keyDown(e); fig.WindowKeyReleaseFcn = @(~,e)keyUp(e);
        fig.WindowButtonMotionFcn = @(~,~)mouseMove(); fig.WindowButtonUpFcn = @(~,~)mouseUp();
        root = uigridlayout(fig,[3 1],'RowHeight',{40,'1x',262},'ColumnWidth',{'1x'},'Padding',[0 0 0 0],'RowSpacing',0,'BackgroundColor',C.bg);
        % ---------- top bar
        top = uigridlayout(root,[1 9],'BackgroundColor',C.panel,'Padding',[14 6 14 6],'ColumnSpacing',16, ...
            'ColumnWidth',{150,230,130,150,'1x',95,95,95,95});
        top.Layout.Row = 1;
        H.brand = lbl(top,'PP DRONE','FontSize',20,'FontWeight','bold','FontColor',C.text,'HorizontalAlignment','left');
        H.sub = lbl(top,'FLIGHT TEST SIMULATOR  //  SIMULATION ONLY','FontSize',10,'FontColor',C.muted,'HorizontalAlignment','left');
        H.status = lbl(top,'READY','FontSize',14,'FontWeight','bold','FontColor',C.muted,'HorizontalAlignment','left');
        H.time = lbl(top,'T+ 00:00.00','FontSize',16,'FontName','Menlo','FontColor',C.text,'HorizontalAlignment','left');
        H.modelbl = lbl(top,'MODE: PILOT','FontSize',11,'FontColor',C.cyan,'HorizontalAlignment','left');
        H.hSim = lbl(top,'SIM','FontSize',11,'FontWeight','bold'); H.hCtl = lbl(top,'CTRL','FontSize',11,'FontWeight','bold');
        H.hMot = lbl(top,'MOTORS','FontSize',11,'FontWeight','bold'); H.hSens = lbl(top,'SENSORS','FontSize',11,'FontWeight','bold');
        % ---------- middle
        mid = uigridlayout(root,[1 3],'ColumnWidth',{318,'1x',372},'RowHeight',{'1x'},'Padding',[8 8 8 4],'ColumnSpacing',8,'BackgroundColor',C.bg);
        mid.Layout.Row = 2;
        buildLeft(mid); buildCenter(mid); buildRight(mid);
        % ---------- bottom plots
        bot = uigridlayout(root,[2 4],'BackgroundColor',C.bg,'Padding',[8 4 8 8],'RowSpacing',6,'ColumnSpacing',6);
        bot.Layout.Row = 3;
        specs = { 'ATTITUDE  actual / desired [deg]','att'; 'ALTITUDE  actual / desired [m]','alt'; 'POSITION  E / N [m]','pos'; 'VELOCITY  E / N / U [m/s]','vel'; ...
                  'TRACKING ERROR  roll / pitch / yaw [deg]','err'; 'PID TERMS  (rate loop)','pid'; 'MOTOR COMMANDS  [%]','cmd'; 'MOTOR RPM','rpm'};
        for i = 1:8
            pn = uipanel(bot,'Title',specs{i,1},'BackgroundColor',C.panel,'ForegroundColor',C.muted,'BorderColor',C.border,'FontSize',10,'FontWeight','bold');
            g = uigridlayout(pn,[1 1],'Padding',[2 2 2 2],'BackgroundColor',C.panel);
            if strcmp(specs{i,2},'pid')
                g.RowHeight = {20,'1x'}; g.ColumnWidth = {'1x'}; g = rebuildGrid(g);
                H.pidAxis = uidropdown(g,'Items',{'ROLL','PITCH','YAW','ALT'},'Value','ROLL','BackgroundColor',C.panel2,'FontColor',C.text,'FontSize',10, ...
                    'ValueChangedFcn',@(s,~)setPidAxis(s.Value)); H.pidAxis.Layout.Row = 1;
                ax = uiaxes(g); ax.Layout.Row = 2;
            else
                ax = uiaxes(g);
            end
            styleAxes(ax); H.ax.(specs{i,2}) = ax;
        end
        createPlotLines();
    end

    function g2 = rebuildGrid(g), g2 = g; end

    function buildLeft(parent)
        pn = uipanel(parent,'Title','PILOT CONTROLS','BackgroundColor',C.panel,'ForegroundColor',C.muted,'BorderColor',C.border,'FontSize',10,'FontWeight','bold');
        pn.Layout.Column = 1;
        g = uigridlayout(pn,[8 2],'RowHeight',{26,26,26,26,26,130,36,'1x'},'ColumnWidth',{'1x','1x'},'Padding',[8 6 8 6],'RowSpacing',5,'ColumnSpacing',6,'BackgroundColor',C.panel);
        H.modeDD = uidropdown(g,'Items',{'PILOT MODE','SCENARIO MODE'},'Value','PILOT MODE','BackgroundColor',C.panel2,'FontColor',C.cyan,'ValueChangedFcn',@(s,~)setModeStr(s.Value));
        H.modeDD.Layout.Row = 1; H.modeDD.Layout.Column = 1;
        H.spawnDD = uidropdown(g,'Items',{'SPAWN: GROUND','SPAWN: HOVER 1 m'},'Value','SPAWN: GROUND','BackgroundColor',C.panel2,'FontColor',C.text,'ValueChangedFcn',@(~,~)resetSim());
        H.spawnDD.Layout.Row = 1; H.spawnDD.Layout.Column = 2;
        H.scDD = uidropdown(g,'Items',strrep(upper(scNames),'_',' '),'Value','HOVER','BackgroundColor',C.panel2,'FontColor',C.text,'Visible','off','ValueChangedFcn',@(~,~)resetSim());
        H.scDD.Layout.Row = 1; H.scDD.Layout.Column = 2;
        H.btnStart = btn(g,'START',@(~,~)toggleRun(),C.cyan); H.btnStart.Layout.Row = 2; H.btnStart.Layout.Column = 1;
        H.btnReset = btn(g,'RESET',@(~,~)resetSim(),C.panel2); H.btnReset.Layout.Row = 2; H.btnReset.Layout.Column = 2;
        H.btnArm = btn(g,'ARM',@(~,~)setArm(~S.armed),C.panel2); H.btnArm.Layout.Row = 3; H.btnArm.Layout.Column = 1;
        H.btnCenter = btn(g,'CENTER STICKS',@(~,~)centerSticks(),C.panel2); H.btnCenter.Layout.Row = 3; H.btnCenter.Layout.Column = 2;
        H.fmDD = uidropdown(g,'Items',{'ANGLE (self-level)','VELOCITY + POS HOLD'},'Value','VELOCITY + POS HOLD','BackgroundColor',C.panel2,'FontColor',C.text,'ValueChangedFcn',@(s,~)setFlightMode(s.Value));
        H.fmDD.Layout.Row = 4; H.fmDD.Layout.Column = [1 2];
        H.tmDD = uidropdown(g,'Items',{'ALTITUDE HOLD (climb rate)','MANUAL COLLECTIVE'},'Value','ALTITUDE HOLD (climb rate)','BackgroundColor',C.panel2,'FontColor',C.text,'ValueChangedFcn',@(s,~)setThrottleMode(s.Value));
        H.tmDD.Layout.Row = 5; H.tmDD.Layout.Column = [1 2];
        % sticks
        H.padL = stickPad(g,1,'THR / YAW'); H.padR = stickPad(g,2,'PITCH / ROLL');
        % numeric readouts
        H.vals = lbl(g,'','FontName','Menlo','FontSize',11,'HorizontalAlignment','left','VerticalAlignment','top'); H.vals.Layout.Row = 7; H.vals.Layout.Column = [1 2];
        H.vals.Text = '';
        % sliders
        sl = {'SENSITIVITY','sensitivity',0.2,2.0,'%.2f'; 'EXPO','expo',0,1,'%.2f'; 'MAX ANGLE [deg]','max_angle_rad',5,35,'%.0f'; ...
              'MAX CLIMB [m/s]','max_climb_mps',0.2,2,'%.2f'; 'MAX SPEED [m/s]','max_velocity_mps',0.5,3,'%.2f'; 'MAX YAW RATE [deg/s]','max_yaw_rate_radps',30,180,'%.0f'};
        % place sliders into a sub-panel to keep grid rows tidy
        sp = uipanel(g,'BorderType','none','BackgroundColor',C.panel); sp.Layout.Row = 8; sp.Layout.Column = [1 2];
        sg = uigridlayout(sp,[8 3],'RowHeight',repmat({20},1,8),'ColumnWidth',{104,'1x',44},'Padding',[0 0 0 0],'RowSpacing',3,'ColumnSpacing',4,'BackgroundColor',C.panel);
        H.sl = struct();
        for i = 1:size(sl,1)
            l = lbl(sg,sl{i,1},'FontSize',9,'FontColor',C.muted,'HorizontalAlignment','left'); l.Layout.Row = i; l.Layout.Column = 1;
            isDeg = any(strcmp(sl{i,2},{'max_angle_rad','max_yaw_rate_radps'}));
            v0 = cfgBase.pilot.(sl{i,2}); if isDeg, v0 = rad2deg(v0); end
            s = uislider(sg,'Limits',[sl{i,3} sl{i,4}],'Value',v0,'MajorTicks',[],'MinorTicks',[],'FontColor',C.muted);
            s.Layout.Row = i; s.Layout.Column = 2;
            vl = lbl(sg,sprintf(sl{i,5},v0),'FontName','Menlo','FontSize',10,'FontColor',C.cyan,'HorizontalAlignment','right'); vl.Layout.Row = i; vl.Layout.Column = 3;
            s.ValueChangingFcn = @(~,e)sliderChanged(sl{i,2},e.Value,isDeg,vl,sl{i,5});
            s.ValueChangedFcn  = @(src,~)sliderChanged(sl{i,2},src.Value,isDeg,vl,sl{i,5});
            H.sl.(sl{i,2}) = s;
        end
        H.noise = uicheckbox(sg,'Text','SENSOR NOISE (placeholder model)','Value',false,'FontColor',C.text,'FontSize',10,'ValueChangedFcn',@(s,~)setNoise(s.Value));
        H.noise.Layout.Row = 7; H.noise.Layout.Column = [1 3];
        H.help = lbl(sg,'W/S thr  A/D yaw  Arrows pitch/roll  Space centre  Enter run  Z arm  R reset','FontSize',8,'FontColor',C.muted,'HorizontalAlignment','left');
        H.help.Layout.Row = 8; H.help.Layout.Column = [1 3];
    end

    function ax = stickPad(g,col,name)
        pn = uipanel(g,'BorderType','none','BackgroundColor',C.panel); pn.Layout.Row = 6; pn.Layout.Column = col;
        gg = uigridlayout(pn,[2 1],'RowHeight',{14,'1x'},'Padding',[0 0 0 0],'RowSpacing',1,'BackgroundColor',C.panel);
        l = lbl(gg,name,'FontSize',9,'FontColor',C.muted); l.Layout.Row = 1;
        ax = uiaxes(gg); ax.Layout.Row = 2; styleAxes(ax); ax.XLim = [-1.1 1.1]; ax.YLim = [-1.1 1.1];
        ax.XTick = []; ax.YTick = []; ax.Box = 'on'; ax.DataAspectRatio = [1 1 1]; ax.Toolbar.Visible = 'off'; disableDefaultInteractivity(ax);
        th = linspace(0,2*pi,60); hold(ax,'on');
        plot(ax,cos(th),sin(th),'Color',C.border,'LineWidth',1,'PickableParts','none');
        plot(ax,[-1 1],[0 0],'Color',C.border,'PickableParts','none'); plot(ax,[0 0],[-1 1],'Color',C.border,'PickableParts','none');
        plot(ax,0.5*cos(th),0.5*sin(th),':','Color',C.border,'PickableParts','none');
        ax.UserData.dot = plot(ax,0,0,'o','MarkerSize',11,'MarkerFaceColor',C.cyan,'MarkerEdgeColor',C.text,'PickableParts','none');
        ax.UserData.which = col;
        ax.ButtonDownFcn = @(~,~)padDown(col);
        hold(ax,'off');
    end

    function buildCenter(parent)
        pn = uipanel(parent,'Title','PRIMARY FLIGHT DISPLAY','BackgroundColor',C.panel,'ForegroundColor',C.muted,'BorderColor',C.border,'FontSize',10,'FontWeight','bold');
        pn.Layout.Column = 2;
        g = uigridlayout(pn,[2 1],'RowHeight',{'1x',30},'Padding',[4 4 4 4],'RowSpacing',4,'BackgroundColor',C.panel);
        ax = uiaxes(g); ax.Layout.Row = 1; H.ax3 = ax;
        ax.Color = [0.045 0.055 0.07]; ax.XColor = 'none'; ax.YColor = 'none'; ax.ZColor = 'none'; ax.Box = 'off';
        ax.Toolbar.Visible = 'off'; disableDefaultInteractivity(ax);
        ax.XLim = [-40 40]; ax.YLim = [-40 40]; ax.ZLim = [0 20]; ax.DataAspectRatio = [1 1 1]; ax.Projection = 'perspective';
        ax.CameraViewAngle = 28; ax.CameraUpVector = [0 0 1]; ax.Clipping = 'off'; hold(ax,'on');
        % ground plane + grid
        patch(ax,[-40 40 40 -40],[-40 -40 40 40],[0 0 0 0],[0.06 0.075 0.09],'EdgeColor','none','PickableParts','none');
        gx = []; for v = -40:2:40, gx = [gx v v nan -40 40 nan]; end %#ok<AGROW>
        gy = []; for v = -40:2:40, gy = [gy -40 40 nan v v nan]; end %#ok<AGROW>
        plot3(ax,gx,gy,zeros(size(gx)),'Color',[0.14 0.17 0.21],'LineWidth',0.5,'PickableParts','none');
        % world axes at origin
        plot3(ax,[0 1],[0 0],[0 0],'Color',C.red,'LineWidth',2,'PickableParts','none'); text(ax,1.1,0,0,'E','Color',C.red,'FontSize',11,'FontWeight','bold');
        plot3(ax,[0 0],[0 1],[0 0],'Color',C.green,'LineWidth',2,'PickableParts','none'); text(ax,0,1.1,0,'N','Color',C.green,'FontSize',11,'FontWeight','bold');
        plot3(ax,[0 0],[0 0],[0 1],'Color',C.blue,'LineWidth',2,'PickableParts','none'); text(ax,0,0,1.1,'UP','Color',C.blue,'FontSize',11,'FontWeight','bold');
        % trail, shadow, drop line, target
        H.trail = plot3(ax,nan,nan,nan,'-','Color',C.cyan,'LineWidth',1.5,'PickableParts','none');
        H.shadow = plot3(ax,0,0,0,'o','MarkerSize',8,'MarkerFaceColor',[0.02 0.02 0.03],'MarkerEdgeColor',C.border,'PickableParts','none');
        H.drop = plot3(ax,[0 0],[0 0],[0 0],':','Color',C.muted,'PickableParts','none');
        H.target = plot3(ax,nan,nan,nan,'+','MarkerSize',12,'Color',C.amber,'LineWidth',1.5,'PickableParts','none');
        % vehicle
        H.arms = plot3(ax,nan,nan,nan,'-','Color',C.text,'LineWidth',3,'PickableParts','none');
        H.armsF = plot3(ax,nan,nan,nan,'-','Color',C.cyan,'LineWidth',3,'PickableParts','none');
        H.rotors = plot3(ax,nan,nan,nan,'-','Color',[0.55 0.6 0.68],'LineWidth',1.2,'PickableParts','none');
        H.body = patch(ax,'XData',nan(4,1),'YData',nan(4,1),'ZData',nan(4,1),'FaceColor',[0.25 0.28 0.33],'EdgeColor',C.text,'PickableParts','none');
        H.thrust = plot3(ax,nan,nan,nan,'-','Color',C.amber,'LineWidth',2,'PickableParts','none');
        H.bx = plot3(ax,nan,nan,nan,'-','Color',C.red,'LineWidth',2,'PickableParts','none');
        H.by = plot3(ax,nan,nan,nan,'-','Color',C.green,'LineWidth',2,'PickableParts','none');
        H.bz = plot3(ax,nan,nan,nan,'-','Color',C.blue,'LineWidth',2,'PickableParts','none');
        H.hud = text(ax,0,0,0,'','Visible','off');
        hold(ax,'off');
        % camera toolbar
        tb = uigridlayout(g,[1 9],'ColumnWidth',{70,70,70,70,70,40,'1x',40,'1x'},'Padding',[0 0 0 0],'ColumnSpacing',4,'BackgroundColor',C.panel);
        tb.Layout.Row = 2;
        cams = {'FOLLOW','CHASE','TOP','SIDE','FREE'};
        for i = 1:5, b = btn(tb,cams{i},@(~,~)setCam(cams{i}),C.panel2); b.Layout.Column = i; b.FontSize = 10; H.cam.(cams{i}) = b; end
        l = lbl(tb,'AZ','FontSize',9,'FontColor',C.muted); l.Layout.Column = 6;
        H.az = uislider(tb,'Limits',[-180 180],'Value',-120,'MajorTicks',[],'MinorTicks',[]); H.az.Layout.Column = 7;
        l = lbl(tb,'DIST','FontSize',9,'FontColor',C.muted); l.Layout.Column = 8;
        H.dist = uislider(tb,'Limits',[0.6 12],'Value',2.4,'MajorTicks',[],'MinorTicks',[]); H.dist.Layout.Column = 9;
        H.el = 25; % fixed elevation for FOLLOW/CHASE
    end

    function buildRight(parent)
        pn = uipanel(parent,'Title','FLIGHT TELEMETRY    TRUE = ideal state   MEAS = modelled sensor','BackgroundColor',C.panel,'ForegroundColor',C.muted,'BorderColor',C.border,'FontSize',10,'FontWeight','bold');
        pn.Layout.Column = 3;
        g = uigridlayout(pn,[1 1],'Padding',[4 4 4 4],'BackgroundColor',C.panel);
        H.tbl = uitable(g,'ColumnName',{'PARAMETER','TRUE','MEAS','UNIT'},'RowName',{},'FontName','Menlo','FontSize',9, ...
            'BackgroundColor',[C.panel;C.panel2],'ForegroundColor',C.text,'ColumnWidth',{100,82,82,52},'RowStriping','on');
        H.tbl.Data = cell(24,4);
    end

    function createPlotLines()
        nm0 = fieldnames(H.ax); for i = 1:numel(nm0), hold(H.ax.(nm0{i}),'on'); end
        cols = {C.cyan,C.green,C.amber,C.red};
        mk = @(ax,n,ls) arrayfun(@(i) plot(ax,nan,nan,ls,'Color',cols{i},'LineWidth',1.2),1:n);
        H.ln.att = mk(H.ax.att,3,'-'); H.ln.attr = mk(H.ax.att,3,'--');
        H.ln.alt = mk(H.ax.alt,1,'-'); H.ln.altr = mk(H.ax.alt,1,'--'); H.ln.altm = plot(H.ax.alt,nan,nan,':','Color',C.muted);
        H.ln.pos = mk(H.ax.pos,2,'-'); H.ln.vel = mk(H.ax.vel,3,'-');
        H.ln.err = mk(H.ax.err,3,'-'); H.ln.pid = mk(H.ax.pid,3,'-');
        H.ln.cmd = mk(H.ax.cmd,4,'-'); H.ln.rpm = mk(H.ax.rpm,4,'-');
        legend(H.ax.att,H.ln.att,{'roll','pitch','yaw'},'TextColor',C.muted,'Color',C.panel,'EdgeColor',C.border,'FontSize',8,'Location','northwest','Box','off');
        legend(H.ax.pid,H.ln.pid,{'P','I','D'},'TextColor',C.muted,'Color',C.panel,'EdgeColor',C.border,'FontSize',8,'Location','northwest','Box','off');
        legend(H.ax.cmd,H.ln.cmd,{'FL','FR','RR','RL'},'TextColor',C.muted,'Color',C.panel,'EdgeColor',C.border,'FontSize',8,'Location','northwest','Box','off','NumColumns',4);
    end

    function styleAxes(ax)
        ax.Color = C.panel2; ax.XColor = C.muted; ax.YColor = C.muted; ax.GridColor = C.border; ax.GridAlpha = 0.6;
        ax.FontSize = 9; ax.Box = 'on'; ax.XGrid = 'on'; ax.YGrid = 'on'; ax.Toolbar.Visible = 'off'; ax.Title.String = '';
        try, ax.TickLength = [0.01 0.01]; catch, end %#ok<NOCOM>
    end
    function l = lbl(parent,txt,varargin)
        l = uilabel(parent,'Text',txt,'FontColor',C.text,'BackgroundColor','none');
        for i = 1:2:numel(varargin), l.(varargin{i}) = varargin{i+1}; end
    end
    function b = btn(parent,txt,cb,bg)
        b = uibutton(parent,'push','Text',txt,'ButtonPushedFcn',cb,'BackgroundColor',bg,'FontColor',C.text,'FontWeight','bold','FontSize',11);
        if isequal(bg,C.cyan), b.FontColor = [0.02 0.04 0.06]; end
    end

% ============================================================ CONTROL LOGIC
    function resetSim()
        wasRunning = S.running; S.running = false; %#ok<NASGU>
        cfg = S.cfg;
        if strcmp(S.mode,'PILOT')
            if contains(H.spawnDD.Value,'HOVER')
                cfg.simulation.initial_position_m = [0;0;1];
                cfg.simulation.initial_motor_rpm = interp1([0;cfg.propulsion.throttle_percent(:)/100],[0;cfg.propulsion.rpm(:)],cfg.controller.hover_command)*ones(4,1);
                S.armed = true;
            else
                S.armed = false;
            end
            S.sim = ppdr.sim_init(cfg,[],'pilot');
            S.thr_manual = 0;
        else
            idx = find(strcmp(strrep(upper(scNames),'_',' '),H.scDD.Value),1);
            sc = ppdr.default_scenario(scNames{idx}); cfg.simulation.duration_s = scDur(idx);
            S.sim = ppdr.sim_init(cfg,sc,'scenario'); S.armed = true; S.scDur = scDur(idx);
        end
        S.sim.cfg = mergePilot(S.sim.cfg);
        S.status = 'READY'; S.msg = ''; S.acc = 0; S.tick = 0; S.nsample = 0; S.sampleCounter = 0; S.ntrail = 0;
        S.trail = nan(3,600); S.hist = zeros(2000,40); S.nhist = 0; S.yawUnw = [0 0]; S.B = newBuffers();
        S.last = []; S.clock = tic; centerSticks();
        % prime telemetry with the initial state
        [~,out0] = ppdr.sim_step(S.sim,currentPilot()); S.last = out0;
        if ~isempty(H) && isfield(H,'btnStart'), H.btnStart.Text = 'START'; end
        updateAll(true);
    end

    function cfg = mergePilot(cfg)
        pc = S.cfg.pilot; cfg.pilot = pc; cfg.sensors.enabled = S.noiseOn;
    end

    function B = newBuffers()
        B.t = nan(1,NB); B.att = nan(3,NB); B.attr = nan(3,NB); B.z = nan(1,NB); B.zr = nan(1,NB); B.zm = nan(1,NB);
        B.pos = nan(2,NB); B.vel = nan(3,NB); B.err = nan(3,NB); B.pid = nan(12,NB); B.u = nan(4,NB); B.rpm = nan(4,NB);
    end

    function toggleRun(), setRunning(~S.running); end
    function setRunning(v)
        if v && strcmp(S.status,'COMPLETE'), resetSim(); end
        if v && strcmp(S.status,'ERROR'), resetSim(); end
        S.running = v; S.clock = tic;
        if v, S.status = 'RUNNING'; H.btnStart.Text = 'PAUSE'; elseif ~strcmp(S.status,'READY') && ~strcmp(S.status,'COMPLETE'), S.status = 'PAUSED'; H.btnStart.Text = 'RESUME'; end
        updateTop();
    end
    function setArm(v)
        S.armed = logical(v); if S.armed, H.btnArm.Text = 'DISARM'; else, H.btnArm.Text = 'ARM'; end
        updateTop();
    end
    function setModeStr(m)
        if contains(upper(m),'SCEN'), S.mode = 'SCENARIO'; H.modeDD.Value = 'SCENARIO MODE'; H.spawnDD.Visible = 'off'; H.scDD.Visible = 'on';
        else, S.mode = 'PILOT'; H.modeDD.Value = 'PILOT MODE'; H.spawnDD.Visible = 'on'; H.scDD.Visible = 'off'; end
        en = ternary(strcmp(S.mode,'PILOT'),'on','off');
        H.fmDD.Enable = en; H.tmDD.Enable = en; H.btnArm.Enable = en; H.btnCenter.Enable = en; H.noise.Enable = 'on';
        resetSim();
    end
    function runScenarioNamed(name)
        setModeStr('SCENARIO'); H.scDD.Value = strrep(upper(name),'_',' '); resetSim(); setRunning(true);
    end
    function setFlightMode(v)
        if contains(upper(v),'ANGLE'), S.flight_mode = 'angle'; H.fmDD.Value = 'ANGLE (self-level)'; else, S.flight_mode = 'velocity'; H.fmDD.Value = 'VELOCITY + POS HOLD'; end
    end
    function setThrottleMode(v)
        if contains(upper(v),'MANUAL'), S.throttle_mode = 'manual'; H.tmDD.Value = 'MANUAL COLLECTIVE'; else, S.throttle_mode = 'altitude'; H.tmDD.Value = 'ALTITUDE HOLD (climb rate)'; end
        S.pad.thr = 0; S.thr_manual = max(0,min(1,S.cfg.controller.hover_command));
    end
    function setNoise(v)
        S.noiseOn = logical(v); H.noise.Value = S.noiseOn; if ~isempty(S.sim), S.sim.cfg.sensors.enabled = S.noiseOn; S.sim.ss = []; end
        updateTop();
    end
    function setPidAxis(v), S.pidAxis = find(strcmp({'ROLL','PITCH','YAW','ALT'},v)); end
    function sliderChanged(field,val,isDeg,vl,fmt)
        if isDeg, v = deg2rad(val); else, v = val; end
        S.cfg.pilot.(field) = v; if ~isempty(S.sim), S.sim.cfg.pilot.(field) = v; end
        vl.Text = sprintf(fmt,val);
    end
    function setCam(m), S.camMode = m; end
    function setSticks(thr,yaw,roll,pitch)       % programmatic stick input (self-test / scripting)
        S.pad.thr = thr; S.pad.yaw = yaw; S.pad.roll = roll; S.pad.pitch = pitch;
        if strcmp(S.throttle_mode,'manual'), S.thr_manual = max(0,min(1,thr)); end
    end
    function centerSticks()
        S.pad = struct('thr',0,'yaw',0,'roll',0,'pitch',0); S.keys = S.pad; S.keyv = S.pad;
    end

    function p = currentPilot()
        thr = max(-1,min(1,S.pad.thr + S.keyv.thr));
        if strcmp(S.throttle_mode,'manual'), thr = S.thr_manual; end
        p = struct('throttle',thr,'roll',max(-1,min(1,S.pad.roll+S.keyv.roll)),'pitch',max(-1,min(1,S.pad.pitch+S.keyv.pitch)), ...
            'yaw',max(-1,min(1,S.pad.yaw+S.keyv.yaw)),'armed',S.armed,'flight_mode',S.flight_mode,'throttle_mode',S.throttle_mode);
    end

    function keyDown(e)
        switch lower(e.Key)
            case 'w', S.keys.thr = 1; case 's', S.keys.thr = -1;
            case 'a', S.keys.yaw = -1; case 'd', S.keys.yaw = 1;
            case 'uparrow', S.keys.pitch = 1; case 'downarrow', S.keys.pitch = -1;
            case 'leftarrow', S.keys.roll = -1; case 'rightarrow', S.keys.roll = 1;
            case 'space', centerSticks();
            case 'return', toggleRun();
            case 'r', resetSim();
            case 'z', setArm(~S.armed);
            case 'l', saveLog();
        end
    end
    function keyUp(e)
        switch lower(e.Key)
            case {'w','s'}, S.keys.thr = 0; case {'a','d'}, S.keys.yaw = 0;
            case {'uparrow','downarrow'}, S.keys.pitch = 0; case {'leftarrow','rightarrow'}, S.keys.roll = 0;
        end
    end
    function padDown(which), S.drag = which; mouseMove(); end
    function mouseUp(), S.drag = 0; end
    function mouseMove()
        if S.drag == 0 || ~strcmp(S.mode,'PILOT'), return, end
        ax = ternary(S.drag==1,H.padL,H.padR); cp = ax.CurrentPoint(1,1:2); x = max(-1,min(1,cp(1))); y = max(-1,min(1,cp(2)));
        if S.drag == 1
            S.pad.yaw = x; if strcmp(S.throttle_mode,'manual'), S.thr_manual = (y+1)/2; S.pad.thr = 0; else, S.pad.thr = y; end
        else
            S.pad.roll = x; S.pad.pitch = y;
        end
    end

% ============================================================ SIMULATION TICK
    function tickFcn()
        if ~isvalid(fig), return, end
        try
            dtw = min(toc(S.clock),0.25); S.clock = tic;   % cap: keeps real time if the GUI stalls
            rampKeys(dtw);
            S.tick = S.tick + 1;
            if S.running
                S.acc = S.acc + dtw*S.speed; n = floor(S.acc/S.sim.dt); S.acc = S.acc - n*S.sim.dt;
                advanceSteps(n);
            end
            updateScene();
            if toc(S.tNum) > 0.10, S.tNum = tic; updateNumbers(); updateTop(); end
            if toc(S.tPlot) > 0.25, S.tPlot = tic; updatePlots(); end
            drawnow limitrate
        catch ME
            S.running = false; S.status = 'ERROR'; S.msg = ME.message; updateTop();
            fprintf(2,'pp_drone_sim: %s\n',ME.message);
        end
    end

    function advanceSteps(n)
        p = currentPilot(); out = S.last;
        for i = 1:n
            if strcmp(S.mode,'PILOT'), [S.sim,out] = ppdr.sim_step(S.sim,p); else, [S.sim,out] = ppdr.sim_step(S.sim,[]); end
            S.sampleCounter = S.sampleCounter + 1;
            if S.sampleCounter >= round(sampleDt/S.sim.dt), S.sampleCounter = 0; S.last = out; recordSample(out); end
            if ~all(isfinite(S.sim.state.position_m)) || ~all(isfinite(S.sim.state.q_wxyz)), error('Non-finite state: simulation diverged'); end
            if strcmp(S.mode,'SCENARIO') && S.sim.t >= S.scDur
                S.running = false; S.status = 'COMPLETE'; H.btnStart.Text = 'START'; break
            end
        end
        S.last = out;
    end

    function rampKeys(dt)
        f = fieldnames(S.keyv);
        for i = 1:numel(f)
            tgt = S.keys.(f{i}); v = S.keyv.(f{i});
            if tgt ~= 0, v = v + sign(tgt-v)*min(abs(tgt-v),4*dt); else, v = v - sign(v)*min(abs(v),8*dt); end
            S.keyv.(f{i}) = v;
        end
        if strcmp(S.throttle_mode,'manual') && S.keys.thr ~= 0
            S.thr_manual = max(0,min(1,S.thr_manual + 0.35*S.keys.thr*dt));
        end
    end

    function recordSample(out)
        T = ppdr.telemetry_sample(out,S.sim.cfg);
        yw = T.euler_true_deg(3); yr = T.att_ref_deg(3); if isnan(yr), yr = T.ref_yaw_deg; end
        S.yawUnw(1) = S.yawUnw(1) + wrap180(yw - mod180(S.yawUnw(1)));
        S.yawUnw(2) = S.yawUnw(1) + wrap180(yr - yw);
        B = S.B; sh = @(M,v) [M(:,2:end), v(:)];
        B.t = [B.t(2:end), T.t_s]; att = [T.euler_true_deg(1:2), S.yawUnw(1)]; attr = [T.att_ref_deg(1:2), S.yawUnw(2)];
        B.att = sh(B.att,att); B.attr = sh(B.attr,attr);
        B.z = [B.z(2:end), T.pos_m(3)]; B.zr = [B.zr(2:end), T.ref_pos_m(3)]; B.zm = [B.zm(2:end), T.pos_meas_m(3)];
        B.pos = sh(B.pos,T.pos_m(1:2)); B.vel = sh(B.vel,T.vel_mps);
        B.err = sh(B.err,T.att_err_deg(:));
        pidv = [T.P(1) T.I(1) T.D(1), T.P(2) T.I(2) T.D(2), T.P(3) T.I(3) T.D(3), T.alt];
        B.pid = sh(B.pid,pidv); B.u = sh(B.u,100*T.u); B.rpm = sh(B.rpm,T.rpm);
        S.B = B; S.T = T;
        % history log (25 Hz)
        if S.nhist >= size(S.hist,1), S.hist(end+2000,:) = 0; end
        S.nhist = S.nhist + 1;
        row = [T.t_s T.pos_m T.vel_mps T.euler_true_deg T.rates_true_dps T.att_ref_deg T.u T.rpm T.total_thrust_N T.current_A ...
            double(T.armed) S.pad.thr+S.keyv.thr S.pad.yaw+S.keyv.yaw S.pad.roll+S.keyv.roll S.pad.pitch+S.keyv.pitch];
        S.hist(S.nhist,1:numel(row)) = row;
        S.ntrail = S.ntrail + 1; idx = mod(S.ntrail-1,600)+1; S.trail(:,idx) = T.pos_m(:);
    end

% ============================================================ GRAPHICS
    function updateAll(~)
        if isempty(S.last), return, end
        S.T = ppdr.telemetry_sample(S.last,S.sim.cfg);
        updateScene(); updateNumbers(); updateTop(); updatePlots();
        H.btnArm.Text = ternary(S.armed,'DISARM','ARM');
    end

    function updateScene()
        if isempty(S.last), return, end
        st = S.sim.state; pos = st.position_m(:); q = st.q_wxyz(:);
        R = quat2R(q); cfgv = S.sim.cfg; MS = 4;               % display scale only (model drawn 4x)
        a = cfgv.geometry.arm_length_m/sqrt(2); rp = cfgv.geometry.prop_diameter_m/2;
        mp = cfgv.geometry.motor_positions_body_m;             % 3x4 body FRD
        % arms: FL FR RR RL = motors 1..4; front arms highlighted
        W = @(pb) pos + MS*(R*pb);
        c0 = W([0;0;0]);
        m = zeros(3,4); for k = 1:4, m(:,k) = W(mp(:,k)); end
        set(H.armsF,'XData',[c0(1) m(1,1) nan c0(1) m(1,2)],'YData',[c0(2) m(2,1) nan c0(2) m(2,2)],'ZData',[c0(3) m(3,1) nan c0(3) m(3,2)]);
        set(H.arms,'XData',[c0(1) m(1,3) nan c0(1) m(1,4)],'YData',[c0(2) m(2,3) nan c0(2) m(2,4)],'ZData',[c0(3) m(3,3) nan c0(3) m(3,4)]);
        th = linspace(0,2*pi,20); rx = []; ry = []; rz = [];
        for k = 1:4
            ring = W(mp(:,k) + [rp*cos(th); rp*sin(th); zeros(1,20)] );
            rx = [rx ring(1,:) nan]; ry = [ry ring(2,:) nan]; rz = [rz ring(3,:) nan]; %#ok<AGROW>
        end
        set(H.rotors,'XData',rx,'YData',ry,'ZData',rz);
        bb = a*0.55; box = [bb bb -bb -bb; -bb bb bb -bb; 0 0 0 0]; bw = zeros(3,4); for k = 1:4, bw(:,k) = W(box(:,k)); end
        set(H.body,'XData',bw(1,:)','YData',bw(2,:)','ZData',bw(3,:)');
        % body frame axes (FRD): x forward, y right, z down
        L = 0.12; set(H.bx,'XData',[c0(1) c0(1)+MS*L*R(1,1)],'YData',[c0(2) c0(2)+MS*L*R(2,1)],'ZData',[c0(3) c0(3)+MS*L*R(3,1)]);
        set(H.by,'XData',[c0(1) c0(1)+MS*L*R(1,2)],'YData',[c0(2) c0(2)+MS*L*R(2,2)],'ZData',[c0(3) c0(3)+MS*L*R(3,2)]);
        set(H.bz,'XData',[c0(1) c0(1)+MS*L*R(1,3)],'YData',[c0(2) c0(2)+MS*L*R(2,3)],'ZData',[c0(3) c0(3)+MS*L*R(3,3)]);
        % thrust vectors (along body -Z, length ~ thrust)
        thr = S.last.motor.thrust_N(:); tx = []; ty = []; tz = [];
        for k = 1:4
            tipw = W(mp(:,k) + [0;0;-0.03*thr(k)]); tx = [tx m(1,k) tipw(1) nan]; ty = [ty m(2,k) tipw(2) nan]; tz = [tz m(3,k) tipw(3) nan]; %#ok<AGROW>
        end
        set(H.thrust,'XData',tx,'YData',ty,'ZData',tz);
        set(H.shadow,'XData',pos(1),'YData',pos(2),'ZData',0.001); set(H.drop,'XData',[pos(1) pos(1)],'YData',[pos(2) pos(2)],'ZData',[0 pos(3)]);
        rf = S.last.reference.position_m(:); set(H.target,'XData',rf(1),'YData',rf(2),'ZData',rf(3));
        n = min(S.ntrail,600); if n > 0
            idx = mod((S.ntrail-n):(S.ntrail-1),600)+1; tr = S.trail(:,idx);
            set(H.trail,'XData',tr(1,:),'YData',tr(2,:),'ZData',tr(3,:));
        else, set(H.trail,'XData',nan,'YData',nan,'ZData',nan); end
        % camera
        d = H.dist.Value; ax = H.ax3; el = H.el; az = H.az.Value;
        qr = quatRel(q); hd = qr; f = [cos(hd); -sin(hd)];
        switch S.camMode
            case 'FREE', return
            case 'TOP', cp = pos + [0; -0.001; d*1.6]; up = [0 1 0];
            case 'SIDE', cp = pos + d*[0; -1; 0.15]; up = [0 0 1];
            case 'CHASE', azc = atan2(-f(2),-f(1)) + deg2rad(az+120); cp = pos + d*[cosd(el)*cos(azc); cosd(el)*sin(azc); sind(el)]; up = [0 0 1];
            otherwise, cp = pos + d*[cosd(el)*cosd(az); cosd(el)*sind(az); sind(el)]; up = [0 0 1];
        end
        set(ax,'CameraUpVector',up,'CameraTarget',pos','CameraPosition',cp');
    end

    function updateNumbers()
        if ~isfield(S,'T') || isempty(S.last), return, end
        T = S.T; f = @(x,fmt) sprintf(fmt,x);
        e = T.euler_true_deg; em = T.euler_meas_deg; p = T.pos_m; pm = T.pos_meas_m; v = T.vel_mps; vm = T.vel_meas_mps; r = T.rates_true_dps; rm = T.rates_meas_dps;
        hdg = mod(e(3),360);
        D = {
         'ATTITUDE','TRUE','MEAS','';
         'ROLL', f(e(1),'%+8.2f'), f(em(1),'%+8.2f'), 'deg';
         'PITCH', f(e(2),'%+8.2f'), f(em(2),'%+8.2f'), 'deg';
         'YAW / HDG', f(hdg,'%8.1f'), f(mod(em(3),360),'%8.1f'), 'deg';
         'POSITION','TRUE','MEAS','';
         'X EAST', f(p(1),'%+8.3f'), f(pm(1),'%+8.3f'), 'm';
         'Y NORTH', f(p(2),'%+8.3f'), f(pm(2),'%+8.3f'), 'm';
         'Z ALTITUDE', f(p(3),'%8.3f'), f(pm(3),'%8.3f'), 'm';
         'VELOCITY','TRUE','MEAS','';
         'V EAST', f(v(1),'%+8.3f'), f(vm(1),'%+8.3f'), 'm/s';
         'V NORTH', f(v(2),'%+8.3f'), f(vm(2),'%+8.3f'), 'm/s';
         'V UP', f(v(3),'%+8.3f'), f(vm(3),'%+8.3f'), 'm/s';
         'BODY RATES','TRUE','MEAS','';
         'ROLL RATE', f(r(1),'%+8.1f'), f(rm(1),'%+8.1f'), 'd/s';
         'PITCH RATE', f(r(2),'%+8.1f'), f(rm(2),'%+8.1f'), 'd/s';
         'YAW RATE', f(r(3),'%+8.1f'), f(rm(3),'%+8.1f'), 'd/s';
         'MOTORS','CMD','RPM','N';
         'M1 FL', f(100*T.u(1),'%6.1f%%'), f(T.rpm(1),'%7.0f'), f(T.thrust_N(1),'%.2f');
         'M2 FR', f(100*T.u(2),'%6.1f%%'), f(T.rpm(2),'%7.0f'), f(T.thrust_N(2),'%.2f');
         'M3 RR', f(100*T.u(3),'%6.1f%%'), f(T.rpm(3),'%7.0f'), f(T.thrust_N(3),'%.2f');
         'M4 RL', f(100*T.u(4),'%6.1f%%'), f(T.rpm(4),'%7.0f'), f(T.thrust_N(4),'%.2f');
         'TOTAL N | WEIGHT', f(T.total_thrust_N,'%8.2f'), f(T.weight_N,'%8.2f'), 'N';
         'BATT A | V (const)', f(T.current_A,'%8.2f'), f(T.battery_V,'%8.1f'), 'A|V';
         'POWER | T/W', f(T.power_W,'%8.0f'), f(T.total_thrust_N/T.weight_N,'%8.2f'), 'W|-';
        };
        H.tbl.Data = D; styleTable(D);
        p = currentPilot(); sh = S.last.pilot_info;
        H.vals.Text = sprintf('THR %+4.0f%%  ROLL %+4.0f%%\nPIT %+4.0f%%  YAW %+4.0f%%', ...
            100*p.throttle,100*p.roll,100*p.pitch,100*p.yaw);
        if isempty(sh), H.vals.Text = 'SCENARIO MODE  -  automated commands'; end
        % stick dots
        if strcmp(S.throttle_mode,'manual'), ty = 2*S.thr_manual-1; else, ty = max(-1,min(1,S.pad.thr+S.keyv.thr)); end
        set(H.padL.UserData.dot,'XData',max(-1,min(1,S.pad.yaw+S.keyv.yaw)),'YData',ty);
        set(H.padR.UserData.dot,'XData',max(-1,min(1,S.pad.roll+S.keyv.roll)),'YData',max(-1,min(1,S.pad.pitch+S.keyv.pitch)));
    end

    function styleTable(D)
        removeStyle(H.tbl);
        hdr = find(ismember(D(:,1),{'ATTITUDE','POSITION','VELOCITY','BODY RATES','MOTORS'}));
        if ~isempty(hdr)
            addStyle(H.tbl,uistyle('FontWeight','bold','FontColor',C.cyan,'BackgroundColor',C.bg),'row',hdr(:)');
        end
    end

    function updatePlots()
        B = S.B; if all(isnan(B.t)), return, end
        t = B.t; tmax = max(t); xl = [tmax-WIN_S tmax]; if ~isfinite(tmax), return, end
        for k = 1:3, set(H.ln.att(k),'XData',t,'YData',B.att(k,:)); set(H.ln.attr(k),'XData',t,'YData',B.attr(k,:)); end
        set(H.ln.alt,'XData',t,'YData',B.z); set(H.ln.altr,'XData',t,'YData',B.zr); set(H.ln.altm,'XData',t,'YData',B.zm);
        for k = 1:2, set(H.ln.pos(k),'XData',t,'YData',B.pos(k,:)); end
        for k = 1:3, set(H.ln.vel(k),'XData',t,'YData',B.vel(k,:)); set(H.ln.err(k),'XData',t,'YData',B.err(k,:)); end
        base = 3*(S.pidAxis-1); for k = 1:3, set(H.ln.pid(k),'XData',t,'YData',B.pid(base+k,:)); end
        for k = 1:4, set(H.ln.cmd(k),'XData',t,'YData',B.u(k,:)); set(H.ln.rpm(k),'XData',t,'YData',B.rpm(k,:)); end
        nm = fieldnames(H.ax); for i = 1:numel(nm), H.ax.(nm{i}).XLim = xl; end
    end

    function updateTop()
        cols = struct('READY',C.muted,'RUNNING',C.green,'PAUSED',C.amber,'ERROR',C.red,'COMPLETE',C.cyan);
        H.status.Text = ['● ' S.status]; H.status.FontColor = cols.(S.status);
        if ~isempty(S.sim), tt = S.sim.t; else, tt = 0; end
        H.time.Text = sprintf('T+ %02d:%05.2f',floor(tt/60),mod(tt,60));
        if strcmp(S.mode,'PILOT'), ms = sprintf('MODE: PILOT  |  %s  |  %s  |  %s',upper(S.flight_mode),upper(S.throttle_mode),ternary(S.armed,'ARMED','DISARMED'));
        else, ms = sprintf('MODE: SCENARIO  |  %s',H.scDD.Value); end
        H.modelbl.Text = ms; H.modelbl.FontColor = ternary(S.armed || strcmp(S.mode,'SCENARIO'),C.cyan,C.amber);
        % health (advisory thresholds, not requirements)
        [sv,cv,mv] = health();
        setH(H.hSim,'SIM',sv); setH(H.hCtl,'CTRL',cv); setH(H.hMot,'MOTORS',mv);
        if S.noiseOn, H.hSens.Text = '● SENS NOISY'; H.hSens.FontColor = C.amber; else, H.hSens.Text = '● SENS IDEAL'; H.hSens.FontColor = C.muted; end
        if strcmp(S.status,'ERROR'), H.status.Tooltip = S.msg; end
    end
    function setH(h,name,v)
        c = {C.green,C.amber,C.red}; h.Text = ['● ' name]; h.FontColor = c{v};
    end
    function [sv,cv,mv] = health()
        sv = 1; cv = 1; mv = 1;
        if strcmp(S.status,'ERROR'), sv = 3; end
        if ~isfield(S,'T') || isempty(S.last), return, end
        T = S.T; qn = norm(S.sim.state.q_wxyz); if abs(qn-1) > 1e-6, sv = 3; end
        if T.tilt_deg > 45, cv = 3; elseif T.tilt_deg > 25 || any(abs(T.att_err_deg(1:2)) > 10), cv = 2; end
        ns = sum(T.u >= 0.999 | (S.armed & T.u <= 1e-3 & T.pos_m(3) > 0.05));
        if ns >= 2, mv = 3; elseif ns == 1, mv = 2; end
        if ~S.armed && T.pos_m(3) > 0.05 && strcmp(S.mode,'PILOT'), mv = 3; end
    end

    function s = getState(), s = S; end
    function f = saveLog()
        dd = fullfile(fileparts(fileparts(here)),'data','pilot_sessions'); if ~exist(dd,'dir'), mkdir(dd); end
        f = fullfile(dd,['pp_session_' char(datetime('now','Format','yyyyMMdd_HHmmss')) '.mat']);
        cols = {'t_s','x_m','y_m','z_m','vx','vy','vz','roll_deg','pitch_deg','yaw_deg','p_dps','q_dps','r_dps','roll_ref','pitch_ref','yaw_ref','u1','u2','u3','u4','rpm1','rpm2','rpm3','rpm4','thrust_N','current_A','armed','stick_thr','stick_yaw','stick_roll','stick_pitch'}; %#ok<NASGU>
        log = S.hist(1:S.nhist,1:31); cfg = S.sim.cfg; mode = S.mode; note = 'simulation only; 4S/1606 reference propulsion; assumptions in cfg'; %#ok<NASGU>
        save(f,'log','cols','cfg','mode','note'); H.status.Tooltip = ['log saved: ' f];
    end
    function closeApp()
        try, stop(S.timer); delete(S.timer); catch, end %#ok<NOCOM>
        if ~isempty(fig) && isvalid(fig), delete(fig); end
    end
end

% ============================================================ helpers (file scope)
function C = palette()
C.bg = [0.043 0.051 0.063]; C.panel = [0.078 0.094 0.114]; C.panel2 = [0.102 0.122 0.149]; C.border = [0.165 0.192 0.227];
C.text = [0.90 0.914 0.929]; C.muted = [0.541 0.576 0.627]; C.cyan = [0.161 0.773 0.965];
C.green = [0.239 0.863 0.518]; C.amber = [1.0 0.69 0.125]; C.red = [1.0 0.302 0.31]; C.blue = [0.35 0.66 1.0];
end
function R = quat2R(q)
q = q(:)/norm(q); w = q(1); x = q(2); y = q(3); z = q(4);
R = [1-2*(y*y+z*z) 2*(x*y-z*w) 2*(x*z+y*w); 2*(x*y+z*w) 1-2*(x*x+z*z) 2*(y*z-x*w); 2*(x*z-y*w) 2*(y*z+x*w) 1-2*(x*x+y*y)];
end
function psi = quatRel(q)
a = [0;-1;0;0]; b = q(:);
qr = [a(1)*b(1)-dot(a(2:4),b(2:4)); a(1)*b(2:4)+b(1)*a(2:4)+cross(a(2:4),b(2:4))];
psi = atan2(2*(qr(1)*qr(4)+qr(2)*qr(3)),1-2*(qr(3)^2+qr(4)^2));
end
function a = wrap180(a), a = mod(a+180,360)-180; end
function a = mod180(a), a = mod(a+180,360)-180; end
function v = ternary(c,a,b), if c, v = a; else, v = b; end, end
