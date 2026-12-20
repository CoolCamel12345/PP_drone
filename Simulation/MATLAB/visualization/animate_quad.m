function fig = animate_quad(results, cfg, playbackRate)
%ANIMATE_QUAD Animate completed 6-DOF simulation logs in 3D.
% No dynamics are calculated here. q_wxyz is scalar-first and rotates body
% FRD vectors into inertial ENU, matching INTERFACES.md.
if nargin < 3, playbackRate = 1; end
required = {'time_s','position_m','q_wxyz','motor_rpm'};
for k=1:numel(required)
    assert(isfield(results,required{k}),'PPDrone:MissingResultField', ...
        'results.%s is required.',required{k});
end
t = results.time_s(:); p = results.position_m;
assert(size(p,1)==numel(t),'position_m row count must match time_s.');
arm = cfg.geometry.arm_length_m;
a = arm/sqrt(2); motorBody = [a,-a,0; a,a,0; -a,a,0; -a,-a,0];
propRadius = cfg.geometry.prop_diameter_m/2;
fig = figure('Name','PP Drone — 3D flight animation','Color','w');
ax = axes(fig); hold(ax,'on'); grid(ax,'on'); axis(ax,'equal'); view(ax,35,25);
xlabel(ax,'East (m)'); ylabel(ax,'North (m)'); zlabel(ax,'Up (m)');
span = max([max(p(:,1))-min(p(:,1)),max(p(:,2))-min(p(:,2)), ...
    max(p(:,3))-min(p(:,3)),2*arm,1]);
xlim(ax,[min(p(:,1))-span/2,max(p(:,1))+span/2]);
ylim(ax,[min(p(:,2))-span/2,max(p(:,2))+span/2]);
zlim(ax,[min(0,min(p(:,3)))-0.2,max(p(:,3))+span/2]);
plot3(ax,p(:,1),p(:,2),p(:,3),'Color',[0.55 0.55 0.55],'LineStyle',':');
groundZ = min(0,min(p(:,3))-0.05);
gx=xlim(ax); gy=ylim(ax); surf(ax,[gx(1) gx(2);gx(1) gx(2)], ...
    [gy(1) gy(1);gy(2) gy(2)],groundZ*ones(2), ...
    'FaceColor',[0.88 0.92 0.88],'FaceAlpha',0.25,'EdgeColor','none');
body1 = plot3(ax,nan,nan,nan,'k-','LineWidth',2);
body2 = plot3(ax,nan,nan,nan,'k-','LineWidth',2);
motors = plot3(ax,nan(4,1),nan(4,1),nan(4,1),'ro','MarkerFaceColor','r');
props = gobjects(4,1);
for i=1:4, props(i)=plot3(ax,nan,nan,nan,'b-','LineWidth',1.2); end
trace = plot3(ax,nan,nan,nan,'m-','LineWidth',1.1);
label = title(ax,'');
stride = max(1,round(numel(t)/600));
for k=1:stride:numel(t)
    R = quatBodyToENU(results.q_wxyz(k,:));
    m = (R*motorBody')'+p(k,:);
    f = (R*[arm,0,0; -arm,0,0]')'+p(k,:);
    s = (R*[0,arm,0; 0,-arm,0]')'+p(k,:);
    set(body1,'XData',f(:,1),'YData',f(:,2),'ZData',f(:,3));
    set(body2,'XData',s(:,1),'YData',s(:,2),'ZData',s(:,3));
    set(motors,'XData',m(:,1),'YData',m(:,2),'ZData',m(:,3));
    theta = 2*pi*results.motor_rpm(k,:)'/60*t(k);
    for i=1:4
        d = R*(propRadius*[cos(theta(i));sin(theta(i));0]);
        set(props(i),'XData',m(i,1)+[-d(1),d(1)], ...
            'YData',m(i,2)+[-d(2),d(2)],'ZData',m(i,3)+[-d(3),d(3)]);
    end
    set(trace,'XData',p(1:k,1),'YData',p(1:k,2),'ZData',p(1:k,3));
    set(label,'String',sprintf('t = %.2f s | altitude = %.2f m',t(k),p(k,3)));
    drawnow;
    if playbackRate > 0 && k+stride<=numel(t)
        pause(max(0,(t(k+stride)-t(k))/playbackRate));
    end
end
end

function R = quatBodyToENU(q)
q=q(:); q=q/norm(q); w=q(1); x=q(2); y=q(3); z=q(4);
R=[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w); ...
   2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w); ...
   2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)];
end
