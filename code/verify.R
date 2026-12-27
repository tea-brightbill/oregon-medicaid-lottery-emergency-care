# Independent projection and household covariance using QR partial regression.
# Executes from repository root. No case-level outputs are written.
stopifnot(getRversion() >= '4.2')
out <- function(n) file.path('results',paste0(n,'.csv'))
readres <- function(n) read.csv(out(n),check.names=FALSE,stringsAsFactors=FALSE)
err <- list()
test <- function(label,calc,ref,tol=1e-8) {
  stopifnot(length(calc)>0L,length(calc)==length(ref),all(is.finite(calc)),all(is.finite(ref)))
  m <- max(abs(calc-ref))
  cat(label,length(calc),format(m,digits=4),'\n')
  err[[length(err)+1L]] <<- data.frame(test=label,values=length(calc),max_error=m,tolerance=tol)
  stopifnot(m<=tol)
}
check <- function(z,d,h,id,v,pre,preany,miss) {
  n <- length(z)
  u <- model.matrix(~factor(h)-1)
  a <- as.numeric(v>0)
  b <- sapply(seq_len(5),function(j) as.numeric(v>=j))
  r <- pmax(0,pmin(4,v-1))
  y <- cbind(D=d,ge1=b[,1],ge2=b[,2],ge3=b[,3],ge4=b[,4],ge5=b[,5],released=v,
             A=a,R=r,T=pmin(v,5),R_minus_A=r-a,repeat_cap3=pmin(r,2),total_cap3=pmin(v,3),
             repeat_released=pmax(0,v-1),above5_released=pmax(0,v-5))
  stopifnot(all(rowSums(b)==pmin(v,5)),all(r+a==pmin(v,5)))
  t <- readres('effects')
  cov <- readres('joint_covariance')
  g <- length(unique(id))
  x <- cbind(u,preany,pmin(pre,5))
  if(any(miss==1)) x <- cbind(x,miss)
  for (spec in c('adjusted','design','person_share')) {
    controls <- if(spec=='adjusted') x else u
    Z <- if(spec=='person_share') u*z else matrix(z,n,1)
    w <- qr.resid(qr(controls),Z)
    wt <- if(ncol(w)>1) colMeans(u) else 1
    a1 <- as.vector(w %*% solve(crossprod(w),wt))
    est <- drop(crossprod(a1,y))
    res <- qr.resid(qr(cbind(controls,Z)),y)
    k <- ncol(controls)+ncol(Z)
    score <- rowsum(res*a1,id,reorder=FALSE)*sqrt(g/(g-1)*(n-1)/(n-k))
    V <- crossprod(score)
    matched <- subset(t,specification==spec & estimand=='ITT')
    o <- matched$outcome
    stopifnot(length(o)==ncol(y),setequal(o,colnames(y)))
    test(paste(spec,'offer'),est[o],matched$estimate)
    test(paste(spec,'SE'),sqrt(diag(V))[o],matched$se)
    crit <- qt(1-.025/matched$interval_family_size,g-1)
    test(paste(spec,'limits'),c(est[o]-crit*sqrt(diag(V))[o],est[o]+crit*sqrt(diag(V))[o]),c(matched$lower,matched$upper))
    H <- subset(cov,specification==spec)
    test(paste(spec,'full covariance'),V[cbind(match(H$row,colnames(V)),match(H$column,colnames(V)))],H$value)
    if(spec!='person_share') {
      # IV moment with residualized offer, actual (not projected) coverage in residual.
      z0 <- as.vector(w)
      denom <- sum(z0*d)
      coef <- drop(crossprod(z0,y[,-1]))/denom
      er <- qr.resid(qr(controls),y[,-1]-outer(d,coef))
      U <- rowsum(er*z0,id,reorder=FALSE)/denom
      se <- sqrt(colSums(U^2)*g/(g-1)*(n-1)/(n-k))
      iv <- subset(t,specification==spec & estimand=='IV')
      stopifnot(nrow(iv)==ncol(y)-1L)
      test(paste(spec,'IV effects'),coef[iv$outcome],iv$estimate)
      test(paste(spec,'IV standard errors'),se[iv$outcome],iv$se)
    }
  }
  write.csv(do.call(rbind,err),out('R_checks'),row.names=FALSE)
}

args <- commandArgs(trailingOnly=TRUE)
stopifnot(length(args)==1L)
# Independently read the three original Stata tables from the locally authorized ZIP.
members <- paste0('OHIE_Public_Use_Files/OHIE_Data/oregonhie_',c('ed','stateprograms','descriptive'),'_vars.dta')
loc <- tempfile('ohie-')
dir.create(loc)
paths <- unzip(args[1],files=members,exdir=loc)
stopifnot(length(paths)==3L)
raw <- lapply(paths,foreign::read.dta,convert.factors=FALSE,convert.dates=FALSE)
stopifnot(all(vapply(raw,function(v)!anyDuplicated(v$person_id),TRUE)))
ed <- raw[[1]]
state <- raw[[2]]
desc <- raw[[3]]
stopifnot(nrow(state)==74922L,nrow(desc)==74922L,nrow(ed)==24646L,all(ed$sample_ed==1))
i <- match(ed$person_id,desc$person_id)
j <- match(ed$person_id,state$person_id)
stopifnot(!anyNA(i),!anyNA(j))
z <- desc$treatment[i]
d <- state$ohp_all_ever_firstn_30sep2009[j]
h <- desc$numhh_list[i]
id <- desc$household_id[i]
x <- ed$num_visit_cens_ed
p <- ed$num_visit_pre_cens_ed
miss <- as.numeric(is.na(p))
post <- is.na(x)
anyv <- ed$any_visit_ed
anyb <- ed$any_visit_pre_ed
v <- ifelse(post,22,x)
pre <- ifelse(miss==1,17,p)
stopifnot(all((v>0)==as.logical(anyv)),all((pre>0)==as.logical(anyb)))
test('cohort checks',c(nrow(ed),length(unique(id)),sum(z),sum(miss),sum(post),sum(complete.cases(x,p))),c(24646,22188,9626,12,24,24615),0)
# Independent QR fits for replication coefficients and variance.
refit <- function(a,b,covars,nm,subset=rep(TRUE,length(z))) {
    W <- cbind(model.matrix(~factor(h)),covars)[subset,,drop=FALSE]
    Q <- qr(W)
    zz <- z[subset]
    u <- qr.resid(Q,zz)
    B <- cbind(b,a)[subset,,drop=FALSE]
    coef <- drop(crossprod(u,B))/sum(u*zz)
    iv <- coef[2]/coef[1]
    E <- qr.resid(Q,B-outer(zz,coef))
    E <- cbind(E,qr.resid(Q,B[,2]-B[,1]*iv))
    cluster <- id[subset]
    M <- rowsum(E*u,cluster)
    G <- nrow(M)
    N <- length(zz)
    se <- sqrt(colSums(M^2)*G/(G-1)*(N-1)/(N-ncol(W)-1))/c(sum(u*zz),sum(u*zz),sum(u*B[,1]))
    rows <- if(nm=='observed') readres('observed_pairs') else {
      data <- readres('replication_models')
      data[data$outcome==nm,]
    }
    test(paste(nm,'replication fit'),c(coef,iv,se),c(rows$estimate,rows$se))
}
refit(anyv,d,anyb,'any')
refit(v,d,cbind(pre,miss),'count')
refit(x,d,p,'observed',complete.cases(x,p))
W <- cbind(model.matrix(~factor(h)),anyb,pmin(pre,5),miss)
r <- pmax(0,pmin(5,v)-1)
s <- qr.resid(qr(W),z)
lower <- upper <- r
lower[post] <- ifelse(s[post]>0,0,4)
upper[post] <- 4-lower[post]
bnd <- readres('coarsening')
test('coarsening stress',drop(lm.fit(cbind(z,W),cbind(lower,r,upper))$coefficients[1,]),c(bnd$min_point,bnd$reference,bnd$max_point))
# Refit design diagnostics with full-model QR and cluster-aggregated residuals.
balance <- function(Z,H,ID,Y) {
  W <- cbind(Z,model.matrix(~factor(H)))
  fit <- lm.fit(W,Y)
  lever <- W %*% solve(crossprod(W))[,1]
  S <- rowsum(fit$residuals*drop(lever),ID)
  G <- nrow(S)
  V <- crossprod(S)*(G/(G-1))*((nrow(W)-1)/(nrow(W)-ncol(W)))
  list(theta=as.vector(fit$coefficients[1,]),se=sqrt(diag(V)),cov=V)
}
y0 <- cbind(desc$birthyear_list[i],desc$female_list[i],desc$english_list[i],desc$first_day_list[i],anyb,pre)
diag1 <- balance(z,h,id,y0)
diag2 <- balance(desc$treatment,desc$numhh_list,desc$household_id,cbind(as.numeric(desc$person_id %in% ed$person_id),desc$birthyear_list))
bal <- readres('balance')
test('balance estimates',c(diag2$theta[1],diag1$theta),bal$estimate)
test('balance standard errors',c(diag2$se[1],diag1$se),bal$se)
test('balance Wald',as.numeric(crossprod(diag1$theta,solve(diag1$cov,diag1$theta)))/6,readres('balance_joint')$F)
rawmeans <- readres('observed')
for (group in c(0,1)) {
  sub <- rawmeans[rawmeans$offer==group,]
  T <- pmin(5,v)
  tab <- cbind(D=d,A=anyv,T=T,R=T-anyv,released=v)
  test(paste('arm totals',group),colSums(tab[z==group,]),sub$total[match(colnames(tab),sub$outcome)],0)
}

check(z,d,h,id,v,pre,anyb,miss)
cat('Independent Stata input and R fits passed.\n')

