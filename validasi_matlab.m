
function validasi_matlab

clc;
close all;

% 1. LOKASI FILE

folder = fileparts(mfilename('fullpath'));
dataFolder = fullfile(folder, 'data');
grafikFolder = fullfile(folder, 'grafik');

if ~exist(grafikFolder, 'dir')
    mkdir(grafikFolder);
end

% 2. PARAMETER FISIKA

m = 100;
r = 0.2;
tau = 250;
k = 50000;
c = 200;
g = 9.81;

tmax = 5;
window = 0.5;

% 3. VARIASI SKENARIO

kode = {'S1', 'S2', 'S3', 'I1', 'I3'};

slack = [0, 0.1, 0.2, 0.1, 0.1];
inersia = [5, 5, 5, 2, 8];

hasil = cell(5, 11);

% 4. PENGATURAN ODE45

options = odeset( ...
    'RelTol', 1e-9, ...
    'AbsTol', 1e-11, ...
    'MaxStep', 0.00025);

% 5. SIMULASI SELURUH SKENARIO

for j = 1:5

    s0 = slack(j);
    I = inersia(j);

    nama = kode{j};

    % Membaca hasil Python
    P = readtable(fullfile( ...
        dataFolder, [nama '.csv']));

    % Waktu kelonggaran habis
    alpha0 = tau / I;

    tc = sqrt(2 * I * s0 / (r * tau));

    % Kondisi saat tali mulai tegang
    z0 = [s0/r; alpha0*tc; 0; 0];

    % Fungsi tegangan tali
    F = @(z) tegangan(z,s0,r,k,c);

    ground = [];
    air = [];
    ta = NaN;

    % Fase beban masih di lantai

    if F(z0) > m*g

        ta = tc;
        za = z0;

    else

        ground = ode45( ...
            @(t,z) [z(2); ...
            (tau-r*F(z))/I; 0; 0], ...
            [tc tmax], z0, ...
            odeset(options, ...
            'Events', @(t,z) ...
            liftEvent(t,z,F,m,g)));

        if isfield(ground,'xe') && ...
                ~isempty(ground.xe)

            ta = ground.xe(end);
            za = ground.ye(:,end);

        end

    end

    % Fase beban telah terangkat

    if ~isnan(ta) && ta < tmax

        air = ode45( ...
            @(t,z) [z(2); ...
            (tau-r*F(z))/I; ...
            z(4); F(z)/m-g], ...
            [ta tmax], za, ...
            odeset(options, ...
            'Events', @groundEvent));

    end

    akhir = tmax;

    if ~isempty(air)
        akhir = air.x(end);
    end

    % Menyamakan waktu Python dan MATLAB

    mask = P.t <= akhir;

    t = P.t(mask);

    Z = evalState( ...
        t,tc,ta,alpha0,ground,air);

    Tmatlab = arrayfun( ...
        @(q) F(Z(:,q)), ...
        1:numel(t))';

    Wmatlab = Z(2,:)';

    Amatlab = (tau-r*Tmatlab)/I;

    % Data Python

    Tpython = P.T(mask);
    Wpython = P.omega(mask);
    Apython = P.alpha(mask);

    % Jendela pengamatan setelah tali tegang

    if min(akhir,P.t(end)) < tc+window-1e-8
        error('Jendela tidak lengkap: %s',nama);
    end

    win = t >= tc-1e-10 & ...
        t <= tc+window+1e-10;

    % Tegangan maksimum
    TmaxP = max(Tpython(win));
    TmaxM = max(Tmatlab(win));

    % Percepatan sudut minimum
    AminP = min(Apython(win));
    AminM = min(Amatlab(win));

    % Dynamic Amplification Factor
    DAFP = TmaxP/(m*g);
    DAFM = TmaxM/(m*g);

    % RMSE kecepatan dan percepatan
    RMSEw = sqrt(mean( ...
        (Wpython(win)-Wmatlab(win)).^2));

    RMSEa = sqrt(mean( ...
        (Apython(win)-Amatlab(win)).^2));

    hasil(j,:) = {nama,tc,ta, ...
        TmaxP,TmaxM,AminP,AminM, ...
        DAFP,DAFM,RMSEw,RMSEa};

    fprintf('Skenario %s selesai\n',nama);

    % Grafik khusus baseline S2

    if strcmp(nama,'S2')

        figure('Color','w');

        plot(t,Wpython,'b-','LineWidth',2);
        hold on;
        plot(t,Wmatlab,'r--','LineWidth',2);

        xlabel('Waktu (s)');
        ylabel('Kecepatan sudut (rad/s)');
        title('Verifikasi Kecepatan Sudut S2');
        legend('Python Euler-Cromer','MATLAB ode45');
        grid on;
        xlim([0 1]);

        saveas(gcf,fullfile( ...
            grafikFolder,'validasi_omega.png'));

        figure('Color','w');

        plot(t,Apython,'b-','LineWidth',2);
        hold on;
        plot(t,Amatlab,'r--','LineWidth',2);

        xlabel('Waktu (s)');
        ylabel('Percepatan sudut (rad/s^2)');
        title('Verifikasi Percepatan Sudut S2');
        legend('Python Euler-Cromer','MATLAB ode45');
        grid on;
        xlim([0 1]);

        saveas(gcf,fullfile( ...
            grafikFolder,'validasi_alpha.png'));

       figure('Theme','light','Color','w');

        plot(t,Tpython,'b-','LineWidth',2);
        hold on;
        plot(t,Tmatlab,'r--','LineWidth',2);

        xlabel('Waktu (s)');
        ylabel('Tegangan tali (N)');
        title('Verifikasi Tegangan Tali S2');
        legend('Python Euler-Cromer','MATLAB ode45');
        grid on;
        xlim([0 1]);
set(gcf,'Color','w');

set(gca, ...
    'Color','w', ...
    'XColor','k', ...
    'YColor','k', ...
    'GridColor',[0.6 0.6 0.6], ...
    'FontSize',12);

set(get(gca,'Title'),'Color','k');
set(get(gca,'XLabel'),'Color','k');
set(get(gca,'YLabel'),'Color','k');

lgd = legend;
set(lgd,'Color','w', ...
    'TextColor','k', ...
    'EdgeColor','k');

        saveas(gcf,fullfile( ...
            grafikFolder,'validasi_T.png'));

    end

end

% 6. MENYIMPAN HASIL VERIFIKASI

output = cell2table(hasil, ...
    'VariableNames', ...
    {'Skenario','t_tegang','t_angkat_matlab', ...
    'Tmax_python','Tmax_matlab', ...
    'Alpha_python','Alpha_matlab', ...
    'DAF_python','DAF_matlab', ...
    'RMSE_omega','RMSE_alpha'});

writetable(output,fullfile( ...
    dataFolder,'validasi_matlab.csv'));

disp(output);

disp('SELURUH VERIFIKASI MATLAB SELESAI');

end


% ======================================
% FUNGSI TEGANGAN TALI
% ======================================

function T = tegangan(z,s0,r,k,c)

x = r*z(1)-z(3)-s0;
xd = r*z(2)-z(4);

if x < -1e-12
    T = 0;
else
    T = max(0,k*max(0,x)+c*xd);
end

end


% ======================================
% DETEKSI BEBAN MULAI TERANGKAT
% ======================================

function [value,isterminal,direction] = ...
    liftEvent(~,z,F,m,g)

value = F(z)-m*g;
isterminal = 1;
direction = 1;

end


% ======================================
% DETEKSI KONTAK ULANG DENGAN LANTAI
% ======================================

function [value,isterminal,direction] = ...
    groundEvent(~,z)

if z(4) >= 0
    value = max(z(3),1e-12);
else
    value = z(3);
end

isterminal = 1;
direction = -1;

end


% ======================================
% MENGGABUNGKAN SELURUH FASE GERAK
% ======================================

function Z = evalState( ...
    t,tc,ta,a0,ground,air)

Z = zeros(4,numel(t));

for n = 1:numel(t)

    q = t(n);

    if q < tc

        Z(:,n) = [0.5*a0*q*q; ...
            a0*q; 0; 0];

    elseif ~isnan(ta) && ...
            q >= ta && ~isempty(air)

        Z(:,n) = deval( ...
            air,min(q,air.x(end)));

    elseif ~isempty(ground)

        Z(:,n) = deval( ...
            ground,min(q,ground.x(end)));

    else

        error('Fase integrasi tidak tersedia.');

    end

end

end
